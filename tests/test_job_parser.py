import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import job_parser  # noqa: E402
from job_schema import CandidateSchema, JobSchema  # noqa: E402


class JsonError(Exception):
    status_code = 400


def _client(create):
    return SimpleNamespace(chat=SimpleNamespace(
        completions=SimpleNamespace(create=create)))


def _reply(content):
    msg = SimpleNamespace(content=content)
    return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


def test_groq_json_400_falls_back_to_second_model():
    models = []
    def create(model, **kw):
        models.append(model)
        if len(models) == 1:
            raise JsonError("Failed to generate JSON")
        return _reply('{"role": "Dev"}')
    result = job_parser.parse_job_description("Python dev job", client=_client(create))
    assert result.role == "Dev"
    assert models == [job_parser.MODEL, job_parser.FALLBACK]


def test_job_schema_role_none_and_blank():
    assert JobSchema(role=None).role == "Unknown role"
    assert JobSchema(role="  ").role == "Unknown role"
    assert JobSchema().role == "Unknown role"
    assert JobSchema.model_validate_json('{"role": null}').role == "Unknown role"
    assert CandidateSchema(name=None).name == "Unknown candidate"


def test_parse_role_null_from_llm():
    def create(model, **kw):
        return _reply('{"role": null, "required_skills": ["Python", null]}')
    result = job_parser.parse_job_description("job", client=_client(create))
    assert result.role == "Unknown role"
    assert result.required_skills == ["Python"]


def test_all_groq_models_unavailable_clear_error():
    models = []
    class NotFound(Exception):
        status_code = 404
    def create(model, **kw):
        models.append(model)
        raise NotFound("model not found")
    with pytest.raises(ValueError, match="all models"):
        job_parser.parse_job_description("job", client=_client(create))
    assert models == list(job_parser.MODELS)
