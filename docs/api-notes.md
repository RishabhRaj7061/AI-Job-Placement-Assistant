# API Notes

Design notes for exposing the extractor as an API:

- Accept either pasted text or an uploaded PDF, but validate both before calling the LLM.
- Return the Pydantic-validated structure as JSON, plus a clear error message when validation fails.
- Keep API keys server-side in environment variables; never send them to the browser.
- Add request size limits so very large PDFs do not block other users.
- Log latency and validation failures to spot prompt or schema problems early.
