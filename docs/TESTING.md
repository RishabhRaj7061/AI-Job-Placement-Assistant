# Testing

## Run the suite

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

## What is covered

- `tests/test_job_schema_defaults.py` — schema defaults for missing fields
- `tests/test_job_schema_validation.py` — invalid values are rejected
- `tests/test_job_schema_serialization.py` — model round-trips through JSON/dict

## Guidelines

- Tests must not call the Groq API or need a real API key; mock LLM responses.
- Use anonymised sample data from `examples/`.
- Add a regression test for every parsing bug fix.
