# AI Job Placement Assistant

Python tool that uses Groq LLMs and Pydantic to extract structured job and resume data from text and PDF files, score candidate-job match, and surface skill gaps.

## Features

- Structured job extraction (`job_schema.py`, `job_parser.py`) with Pydantic validation
- Resume parsing from text and PDF (`resume_parser.py`, `pdf_reader.py`)
- Match scoring between candidate skills and job requirements (`match_scorer.py`)
- Soft-skill detection (`soft_skills.py`) and parsed result cards (`parsed_card.py`)
- SQLite persistence (`database.py`) and authentication (`auth.py`)
- Streamlit interface (`app.py`) and CLI entry point (`main.py`)

## Setup

```bash
pip install -r requirements.txt
```

Set your Groq API key in a local `.env` file (never commit it):

```bash
GROQ_API_KEY=your_key_here
```

## Run

```bash
streamlit run app.py
```

## Tests

```bash
python -m pytest tests/ -v
```

## Project structure

See `docs/ARCHITECTURE.md` for module responsibilities and data flow.
