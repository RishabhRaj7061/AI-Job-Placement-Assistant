# Architecture

The assistant turns unstructured resume and job text into validated, structured data.

## Flow

1. Input arrives as pasted text or an uploaded PDF.
2. PDF text is extracted before any model call.
3. The Groq LLM is prompted to return fields matching the Pydantic schemas.
4. Pydantic validates types and required fields, so downstream code can trust the shape of the data.
5. The structured result is shown to the user for review instead of being treated as final truth.

## Why validation matters

LLM output can omit fields or change formats. Validating at the boundary keeps those problems visible and prevents malformed data from spreading through the app.
