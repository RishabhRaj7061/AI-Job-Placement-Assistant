
import io
import json
import os

from dotenv import load_dotenv

from job_schema import CandidateSchema, JobSchema

MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
FALLBACK = "openai/gpt-oss-20b"  # if MODEL is unavailable on the Groq account
MODELS = (MODEL, FALLBACK, "llama-3.3-70b-versatile")
MAX_CHARS, MAX_TOKENS = 6000, 4096# small/fast; avoids Groq 413s

def _client():
    load_dotenv()
    if not (api_key := os.getenv("GROQ_API_KEY")):
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")
    from groq import Groq  # lazy: tests need no API key
    return Groq(api_key=api_key)

def _trim(text: str, limit: int = MAX_CHARS) -> str:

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

def _ocr_pdf(data: bytes) -> str:
    import base64
    from PIL import Image
    from pypdf import PdfReader
    out = []
    for page in list(PdfReader(io.BytesIO(data)).pages)[:5]:
        imgs = list(page.images)
        if not imgs:
            continue
        raw = max(imgs, key=lambda i: len(i.data)).data
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        im.thumbnail((1600, 2200))
        buf = io.BytesIO(); im.save(buf, 'JPEG', quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode()
        for model in ('meta-llama/llama-4-scout-17b-16e-instruct', 'meta-llama/llama-4-maverick-17b-128e-instruct'):
            try:
                r = _client().chat.completions.create(model=model, temperature=0, max_tokens=4096, messages=[{'role': 'user', 'content': [{'type': 'text', 'text': 'Transcribe all text in this scanned document page exactly. Output only the text.'}, {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + b64}}]}])
                out.append(r.choices[0].message.content or ''); break
            except Exception:
                continue
    return '\n'.join(out).strip()
_orig_extract_text = extract_text

def extract_text(filename: str, data: bytes) -> str:
    text = _orig_extract_text(filename, data)
    if filename.lower().endswith('.pdf') and len(text) < 200:
        return _ocr_pdf(data) or text
    return text

def _ocr_pdf(data: bytes) -> str:
    import base64
    from PIL import Image
    from pypdf import PdfReader
    out = []
    for page in list(PdfReader(io.BytesIO(data)).pages)[:5]:
        imgs = list(page.images)
        print('OCR page images:', len(imgs), flush=True)
        if not imgs:
            continue
        raw = max(imgs, key=lambda i: len(i.data)).data
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        im.thumbnail((1600, 2200))
        buf = io.BytesIO(); im.save(buf, 'JPEG', quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode()
        try:
            r = _client().chat.completions.create(model='qwen/qwen3.8-27b', temperature=0, max_tokens=4096, messages=[{'role': 'user', 'content': [{'type': 'text', 'text': 'Transcribe all text in this scanned document page exactly. Output only the text.'}, {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + b64}}]}])
            out.append(r.choices[0].message.content or '')
        except Exception as e:
            print('OCR failed:', e, flush=True)
    print('OCR chars:', sum(len(x) for x in out), flush=True)
    return '\n'.join(out).strip()

_orig_extract_text2 = extract_text

def extract_text(filename: str, data: bytes) -> str:
    text = _orig_extract_text2(filename, data)
    print('extract_text', filename, len(text), flush=True)
    if filename.lower().endswith('.pdf') and len(text) < 2000:
        ocr = _ocr_pdf(data)
        return ocr if len(ocr) > len(text) else text
    return text

# Fallback: if AI returns no skills, scan text for known skills (fixes 0% match)
_KNOWN=["Python","FastAPI","REST APIs","Streamlit","SQL","SQLite","MongoDB","ChromaDB","Pydantic","SQLModel","RAG","LLM","Embeddings","Semantic Search","AI Agents","TF-IDF","OCR","Git","GitHub","Docker","Java","JavaScript","React","HTML","CSS","Django","Flask","Machine Learning","Data Structures","Communication","Teamwork","Problem Solving","Leadership"]
_orig_parse_job=parse_job_description
_orig_parse_resume=parse_resume
def _scan(text):
    low=text.lower();return [s for s in _KNOWN if s.lower() in low]
def parse_job_description(text, client=None):
    job=_orig_parse_job(text, client)
    if not job.required_skills and not job.preferred_skills:
        job.required_skills=_scan(text)
    return job
def parse_resume(text, client=None):
    cand=_orig_parse_resume(text, client)
    if not cand.skills:
        cand.skills=_scan(text)
    return cand
