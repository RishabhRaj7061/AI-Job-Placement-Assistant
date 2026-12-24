# AI Job Placement Assistant

Live app: https://ai-job-placement-frontend-1wvp.onrender.com/
Created by Rishabh Raj


A small, easy-to-explain full-stack Python project: paste a job description, add a candidate resume, and get a clear skill-match score with matched and missing skills.

![Tests](https://github.com/RishabhRaj7061/AI-Job-Placement-Assistant/actions/workflows/tests.yml/badge.svg)

## Architecture

```text
Streamlit frontend (app.py)
        |  HTTP requests
        v
FastAPI backend (main.py)
        |-- Groq LLM + Pydantic parsing (job_parser.py, job_schema.py)
        |-- Explainable scoring (match_scorer.py)
        `-- SQLite database via SQLModel (database.py) -> app.db
```

| Layer | Tool | File |
| --- | --- | --- |
| Frontend | Streamlit, light-by-default UI; one Parse button for job + resume, Clean data below it | `app.py` |
| Backend | FastAPI + Uvicorn | `main.py` |
| AI parsing | Groq LLM, JSON output checked by Pydantic | `job_parser.py`, `job_schema.py` |
| Scoring | Plain Python, no black box | `match_scorer.py` |
| Database | SQLite through SQLModel/SQLAlchemy | `database.py` |
| Tests | pytest + GitHub Actions | `tests/test_app.py`, `.github/workflows/tests.yml` |

## Features

- Parse a job description (pasted text or a public Google Docs/Drive link shared as 'Anyone with the link'; private links show a clear error) into role, company, location, salary, required/preferred skills and experience.
- Parse a resume from PDF, DOCX, TXT upload, or pasted text.
- Edit parsed skills before scoring, so a human can correct the LLM.
- Explainable score: **90% required skills + 10% preferred skills** (100% required when no preferred skills are listed), with simple aliases such as JS = JavaScript.
- Animated, readable Streamlit UI with light/dark toggle, sample data, result download and match history.
- Every match is saved in SQLite and shown in the History tab.
- Import-safe modules: importing a file never calls the LLM or scans folders.

## Run it

Requires Python 3.11+.

```bash
git clone https://github.com/RishabhRaj7061/AI-Job-Placement-Assistant.git
cd AI-Job-Placement-Assistant
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your real GROQ_API_KEY in .env
```

Start the backend in one terminal:

```bash
uvicorn main:app --reload
# API docs: http://127.0.0.1:8000/docs
```

Start the frontend in a second terminal:

```bash
streamlit run app.py
# UI: http://localhost:8501
```

No Groq key yet? Upload a resume and calculate a match — scoring and SQLite history work without the LLM. Parsing real job/resume text needs `GROQ_API_KEY`.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Check the API is alive |
| POST | `/parse-job` | Job description text -> structured job |
| POST | `/parse-resume` | Resume file or text -> structured candidate |
| POST | `/match` | Job + candidate -> score, saved to SQLite |
| GET | `/matches` | Saved match history |

## Tests

```bash
pip install pytest
python -m pytest -q
```

Tests use a fake Groq client, so they need no API key and no network. They cover scoring, skill aliases, job/resume parsing, TXT extraction, the SQLite round trip, and the FastAPI health/match endpoints. GitHub Actions runs the same tests on every push to `main`.

## Project files

```text
app.py            Streamlit frontend (light/dark, animated)
main.py           FastAPI backend endpoints
database.py       SQLite + SQLModel storage
job_parser.py     Groq parsing + PDF/DOCX/TXT text extraction
job_schema.py     Shared Pydantic job/candidate/result models
match_scorer.py   Explainable skill-match scoring
tests/test_app.py Automated tests
requirements.txt  pip dependencies
pyproject.toml    Project metadata and dependencies
.env.example      Example environment variables (copy to .env)
```

## Interview explanation (30 seconds)

"The Streamlit frontend sends the job and resume to a FastAPI backend. The backend uses a Groq LLM to extract structured data, and Pydantic validates that JSON so the rest of the app always receives a clean, predictable shape. Scoring is deliberately simple and explainable — 90% required skills and 10% preferred skills — so I can show exactly which skills matched and which are missing. Each result is saved in SQLite through SQLModel, which gives a match history without needing a separate database server."

## Notes

- Resume text is sent to Groq for parsing; do not upload resumes you do not have permission to process.
- `app.db` and `.env` are local files and are git-ignored.
- If you use `uv`, run `uv sync` once to refresh `uv.lock` for the new dependencies.
