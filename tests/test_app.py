"""Tests need no Groq key and no network: the LLM client is faked."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
from job_parser import extract_text, parse_job_description, parse_resume
from job_schema import CandidateSchema, JobSchema
from match_scorer import score_match


def test_score_is_explainable():
    job = JobSchema(role="Python Developer", required_skills=["Python", "SQL", "FastAPI"],
                    preferred_skills=["Streamlit"])
    candidate = CandidateSchema(name="Demo", skills=["python", "SQL", "Streamlit"])
    result = score_match(job, candidate)
    assert result.score == 70.0  # 90 * 2/3 required + 10 * 1/1 preferred
    assert result.matched_skills == ["Python", "SQL"]
    assert result.missing_skills == ["FastAPI"]


def test_skill_aliases():
    job = JobSchema(required_skills=["JavaScript"])
    result = score_match(job, CandidateSchema(skills=["JS"]))
    assert result.score == 100.0


class FakeGroq:
    """Stands in for the Groq client and returns fixed JSON."""

    def __init__(self, payload):
        message = SimpleNamespace(content=json.dumps(payload))
        reply = SimpleNamespace(choices=[SimpleNamespace(message=message)])
        create = lambda **kwargs: reply
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=create))


def test_parse_job_with_fake_groq():
    fake = FakeGroq({"role": "Data Analyst", "required_skills": ["SQL", "Python"],
                     "preferred_skills": [], "minimum_experience": 1})
    job = parse_job_description("Data Analyst, SQL and Python", client=fake)
    assert job.role == "Data Analyst"
    assert job.required_skills == ["SQL", "Python"]


def test_parse_resume_with_fake_groq():
    fake = FakeGroq({"name": "Demo Candidate", "skills": ["Python"], "experience_years": 2})
    candidate = parse_resume("Demo Candidate, Python", client=fake)
    assert candidate.name == "Demo Candidate"
    assert candidate.skills == ["Python"]


def test_extract_text_from_txt():
    assert extract_text("resume.txt", b"Hello Python") == "Hello Python"


def test_database_round_trip(tmp_path):
    engine = database.get_engine(f"sqlite:///{tmp_path}/test.db")
    database.init_db(engine)
    result = score_match(JobSchema(role="Dev", required_skills=["Python"]),
                         CandidateSchema(name="Demo", skills=["Python"]))
    database.save_match(result, db_engine=engine)
    rows = database.list_matches(db_engine=engine)
    assert rows[0]["candidate_name"] == "Demo"
    assert rows[0]["score"] == 100.0
    assert rows[0]["matched_skills"] == ["Python"]


def test_api_health_and_match():
    from fastapi.testclient import TestClient

    from main import app

    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        response = client.post("/match", json={
            "job": {"role": "Dev", "required_skills": ["Python", "SQL"]},
            "candidate": {"name": "Demo", "skills": ["Python"]},
        })
        assert response.status_code == 200
        assert response.json()["score"] == 50.0
        assert client.get("/matches").status_code == 200

def test_job_schema_coerces_llm_string_fields():
    job = JobSchema(preferred_skills="Docker, AWS", minimum_experience="2 years")
    assert job.preferred_skills == ["Docker", "AWS"]
    assert job.minimum_experience == 2


def test_parse_job_coerces_string_preferred_skills_and_experience():
    payload = {
        "role": "Backend Developer",
        "required_skills": ["Python", "FastAPI"],
        "preferred_skills": "Docker, AWS",
        "minimum_experience": "2 years",
    }
    job = parse_job_description("Backend role", client=FakeGroq(payload))
    assert job.preferred_skills == ["Docker", "AWS"]
    assert job.minimum_experience == 2

import pytest

import job_parser
from job_parser import _trim


class FlakyGroq(FakeGroq):
    """FakeGroq that records calls and raises 413 a set number of times."""

    def __init__(self, payload, failures):
        super().__init__(payload)
        self.calls, self.failures = [], failures
        create = self.chat.completions.create

        def recording(**kwargs):
            self.calls.append(kwargs)
            if self.failures:
                self.failures -= 1
                raise RuntimeError("413 Request Entity Too Large")
            return create(**kwargs)

        self.chat.completions.create = recording


def test_trim_keeps_head_and_tail():
    trimmed = _trim("A" * 5000 + " " + "B" * 5000)
    assert len(trimmed) == 6000
    assert trimmed.startswith("A") and trimmed.endswith("B")
    assert "[truncated]" in trimmed
    assert _trim(" a\n  b ") == "a b"


def test_parse_caps_request_and_retries_half_on_413():
    client = FlakyGroq({"role": "Dev", "required_skills": ["Python"]}, failures=1)
    assert parse_job_description("x" * 20000, client=client).role == "Dev"
    first, second = client.calls
    assert len(first["messages"][1]["content"]) == 6000
    assert len(second["messages"][1]["content"]) == 3000
    assert first["max_tokens"] == second["max_tokens"] == 1024
    assert len(first["messages"][0]["content"]) < 700  # compact prompt
    source = Path(job_parser.__file__).read_text()
    assert 'os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")' in source


def test_parse_413_twice_gives_clear_error():
    client = FlakyGroq({}, failures=2)
    with pytest.raises(ValueError, match=r"too large for Groq \(413\).*shorter"):
        parse_resume("x" * 20000, client=client)
    assert len(client.calls) == 2


def test_parse_falls_back_when_model_unavailable(monkeypatch):
    monkeypatch.setattr(job_parser, "MODEL", "llama-3.1-8b-instant")
    client, calls = FakeGroq({"role": "Dev"}), []
    create = client.chat.completions.create

    def missing(**kwargs):
        calls.append(kwargs["model"])
        if kwargs["model"] == job_parser.MODEL:
            raise RuntimeError("404 model_not_found")
        return create(**kwargs)

    client.chat.completions.create = missing
    assert parse_job_description("Python Dev", client=client).role == "Dev"
    assert calls == ["llama-3.1-8b-instant", "openai/gpt-oss-20b"]
