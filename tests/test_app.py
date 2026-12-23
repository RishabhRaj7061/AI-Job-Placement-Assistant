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
