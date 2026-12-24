# FAQ

## Do I need an API key?

Yes. Extraction uses Groq LLMs, so set `GROQ_API_KEY` in `.env` (see `.env.example`).

## Is my resume data stored?

Parsed records are stored in a local SQLite database that is git-ignored. Text you submit is sent to Groq for extraction, so avoid submitting data you are not comfortable sharing with that service.

## Which input formats are supported?

Pasted text and PDF files for both job descriptions and resumes.

## Why is a field `Not specified`?

The source text did not mention it, so the schema default is used instead of guessing.

## How is the match score calculated?

It compares the skills extracted from your resume with the required and preferred skills in the job description; see `match_scorer.py`.

## Can I run it without Streamlit?

Yes, `main.py` provides a command-line entry point.
