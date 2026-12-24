# Data Privacy

## What data the app handles

Job descriptions and resumes can contain names, emails, phone numbers, and work history. Treat all inputs as personal data.

## Where data goes

- Text submitted for extraction is sent to the Groq API for LLM processing.
- Parsed records are stored in a local SQLite database (`database.py`), which is git-ignored and must never be committed.
- API keys live only in your local `.env` file.

## Good practice

- Remove personal identifiers before sharing inputs in issues or pull requests; use `examples/` samples instead.
- Delete the local database when you no longer need stored records.
- Rotate your Groq API key immediately if it is ever exposed.
