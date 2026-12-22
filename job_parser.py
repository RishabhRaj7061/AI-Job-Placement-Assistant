"""Groq + Pydantic parsing. Importing this file does no work:
no API call, no folder scan, nothing runs until a function is called.
"""

import io
import json
import os

from dotenv import load_dotenv

from job_schema import CandidateSchema, JobSchema

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def _client():
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")
    from groq import Groq  # imported lazily so tests need no API key

    return Groq(api_key=api_key)


def _parse(text: str, schema, label: str, client=None):
    if not text.strip():
        raise ValueError(f"{label} text is empty.")
    client = client or _client()
    fields = ", ".join(schema.model_fields)
    prompt = (
        f"Extract this {label} as JSON only, with exactly these keys: {fields}. "
        "Use null when a value is not present. Skills must be a list of strings.\n\n"
        + text[:12000]
    )
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0,
    )
    data = json.loads(reply.choices[0].message.content)
    return schema.model_validate(data)  # Pydantic checks the LLM output


def parse_job_description(text: str, client=None) -> JobSchema:
    return _parse(text, JobSchema, "job description", client)


def parse_resume(text: str, client=None) -> CandidateSchema:
    return _parse(text, CandidateSchema, "resume", client)


def extract_text(filename: str, data: bytes) -> str:
    """Read plain text from an uploaded PDF, DOCX or TXT resume."""
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        pages = [page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages]
        return "\n".join(pages).strip()
    if name.endswith(".docx"):
        from docx import Document

        document = Document(io.BytesIO(data))
        lines = [p.text for p in document.paragraphs]
        lines += [cell.text for table in document.tables for row in table.rows for cell in row.cells]
        return "\n".join(lines).strip()
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore").strip()
    raise ValueError("Please upload a PDF, DOCX or TXT file.")
