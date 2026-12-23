"""FastAPI backend. Run: uvicorn main:app --reload

Endpoints:
  GET  /health        check the API is alive
  POST /parse-job     job text or Google Docs/Drive link -> JobSchema (Groq)
  POST /parse-resume  resume file or text   -> CandidateSchema (Groq)
  POST /match         job + candidate       -> score, saved to SQLite
  GET  /matches       saved match history from SQLite
"""

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

import database
from google_docs import fetch_google_doc_text
from job_parser import extract_text, parse_job_description, parse_resume
from job_schema import CandidateSchema, JobSchema, MatchRequest, MatchResult
from match_scorer import score_match

# Simple flow: frontend sends job/resume here -> parsers make clean data ->
# match_scorer gives score -> database saves history. No AI logic in this file.
app = FastAPI(title="AI Job Placement Assistant")


@app.on_event("startup")
def startup() -> None:
    database.init_db()


class JobInput(BaseModel):
    text: str | None = None
    url: str | None = None  # public Google Docs / Drive link


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/parse-job", response_model=JobSchema)
def parse_job(payload: JobInput) -> JobSchema:
    try:
        if payload.url and payload.url.strip():
            job_text = fetch_google_doc_text(payload.url)
        elif payload.text and payload.text.strip():
            job_text = payload.text
        else:
            raise ValueError(
                "Paste a job description or a public Google Docs / Drive link."
            )
        return parse_job_description(job_text)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/parse-resume", response_model=CandidateSchema)
async def parse_resume_endpoint(
    file: UploadFile | None = File(default=None),
    text: str | None = Form(default=None),
) -> CandidateSchema:
    try:
        if file is not None and file.filename:
            resume_text = extract_text(file.filename, await file.read())
        elif text:
            resume_text = text
        else:
            raise ValueError("Upload a resume file or paste resume text.")
        if not resume_text.strip():
            raise ValueError("No readable text found in that resume.")
        return parse_resume(resume_text)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/match", response_model=MatchResult)
def match(payload: MatchRequest) -> MatchResult:
    database.init_db()
    result = score_match(payload.job, payload.candidate)
    database.save_match(result)
    return result


@app.get("/matches")
def matches() -> list[dict]:
    database.init_db()
    return database.list_matches()
