# Contributing

Thanks for improving AI Job Placement Assistant.

## Getting started

1. Fork and clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your own Groq API key.
4. Run the app: `streamlit run app.py`

## Before opening a pull request

- Keep changes focused: one feature or fix per pull request.
- Add or update tests in `tests/` for parsing, schema, or scoring changes.
- Run `python -m pytest tests/ -v` and make sure everything passes.
- Never commit API keys, resumes, or other personal data.
- Use clear commit messages, e.g. `fix: handle empty resume text`.

## Reporting bugs

Open an issue with steps to reproduce, expected behaviour, actual behaviour, and your Python version. Remove personal data from any sample job or resume text you share.
