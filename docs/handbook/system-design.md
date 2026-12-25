# System design

- Accept job descriptions and resumes as text or PDF uploads.
- Extract raw text first so parsing failures are visible early.
- Send bounded text to the Groq model with a schema-shaped prompt.
- Validate the response with Pydantic before displaying or storing it.
- Return field-level errors when required data is missing.
- Keep prompts versioned so extraction changes can be compared.
