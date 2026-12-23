"""Groq + Pydantic parsing; importing this file does no work."""
import io
import json
import os

from dotenv import load_dotenv

from job_schema import CandidateSchema, JobSchema

MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
FALLBACK = "openai/gpt-oss-20b"  # if MODEL is unavailable on the Groq account
MODELS = (MODEL, FALLBACK, "llama-3.3-70b-versatile")
MAX_CHARS, MAX_TOKENS = 6000, 1024# small/fast; avoids Groq 413s

def _client():
    load_dotenv()
    if not (api_key := os.getenv("GROQ_API_KEY")):
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")
    from groq import Groq  # lazy: tests need no API key
    return Groq(api_key=api_key)

def _trim(text: str, limit: int = MAX_CHARS) -> str:
    """Collapse whitespace, keep head+tail."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    marker, head = " ...[truncated]... ", limit * 2 // 3
    return text[: head - len(marker)] + marker + text[head - limit :]

def _parse(text: str, schema, label: str, client=None):
    if not text.strip():
        raise ValueError(f"The {label} text is empty.")
    fields = ", ".join(f"{k}:{v.annotation}" for k, v in schema.model_fields.items())
    prompt = f"Extract {label} as JSON only, keys/types: {fields}. Unknown: null, lists: []. Never invent."
    for model in dict.fromkeys(MODELS):
        for limit in (MAX_CHARS, MAX_CHARS // 2):  # on 413, retry once at half size
            try:
                reply = (client or _client()).chat.completions.create(
                    model=model, temperature=0, max_tokens=MAX_TOKENS,
                    response_format={"type": "json_object"},
                    messages=[{"role": "system", "content": prompt},
                              {"role": "user", "content": _trim(text, limit)}])
            except Exception as exc:
                code, msg = getattr(exc, "status_code", None), str(exc)
                if code == 413 or "413" in msg:
                    if limit == MAX_CHARS // 2:
                        raise ValueError("Document is too large for Groq (413) even after "
                                         "shortening it. Please use a shorter text or file.") from exc
                    continue
                if code in (400, 404) or "model" in msg:
                    break  # try FALLBACK
                raise
            try:
                return schema.model_validate(json.loads(reply.choices[0].message.content or "{}"))
            except Exception:
                break
    raise ValueError("Groq parsing failed on all models. Check GROQ_API_KEY and GROQ_MODEL.")

def parse_job_description(text: str, client=None) -> JobSchema:
    return _parse(text, JobSchema, "job description", client)

def parse_resume(text: str, client=None) -> CandidateSchema:
    return _parse(text, CandidateSchema, "resume", client)

def extract_text(filename: str, data: bytes) -> str:
    """Plain text from an uploaded PDF, DOCX or TXT file."""
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages).strip()
    if name.endswith(".docx"):
        from docx import Document
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        lines += [c.text for t in doc.tables for r in t.rows for c in r.cells]
        return "\n".join(lines).strip()
    if name.endswith(".txt"):
        return data.decode(errors="ignore").strip()
    raise ValueError("Unsupported file type. Upload a PDF, DOCX or TXT file.")
