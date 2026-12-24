# Architecture

## Data flow

1. Input: job description or resume as pasted text or an uploaded PDF.
2. `pdf_reader.py` extracts raw text from PDFs.
3. `job_parser.py` / `resume_parser.py` send text to a Groq LLM and validate the reply against Pydantic schemas (`job_schema.py`).
4. `match_scorer.py` compares candidate skills with job requirements; `soft_skills.py` detects soft skills in the text.
5. `parsed_card.py` formats results for display; `database.py` persists records in SQLite; `auth.py` handles user authentication.
6. `app.py` is the Streamlit UI and `main.py` is the CLI entry point.

## Design notes

- LLM output is never trusted directly: Pydantic validation rejects malformed fields and supplies safe defaults for missing values.
- Secrets come from environment variables only (see `.env.example`).
- Personal data stays in the local database, which is git-ignored.
