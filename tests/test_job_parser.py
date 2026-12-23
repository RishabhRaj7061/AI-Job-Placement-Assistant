import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import job_parser  # noqa: E402


class JsonError(Exception):
    status_code = 400


def test_groq_json_400_falls_back_to_second_model():
    models = []
    def create(model, **kw):
        models.append(model)
        if len(models) == 1:
            raise JsonError("Failed to generate JSON")
        msg = SimpleNamespace(content='{"role": "Dev"}')
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])
    client = SimpleNamespace(chat=SimpleNamespace(
        completions=SimpleNamespace(create=create)))
    result = job_parser.parse_job_description("Python dev job", client=client)
    assert result.role == "Dev"
    assert models == [job_parser.MODEL, job_parser.FALLBACK]
