"""FastAPI backend. Run: uvicorn main:app --reload

Endpoints:
  GET  /health        check the API is alive
  POST /parse-job     job description text  -> JobSchema (Groq)
  POST /parse-resume  resume file or text   -> CandidateSchema (Groq)
  POST /match         job + candidate       -> score, saved to SQLite
  GET  /matches       saved match history from SQLite
"""

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

import database
from job_parser import extract_text, parse_job_description, parse_resume
from job_schema import CandidateSchema, JobSchema, MatchRequest, MatchResult
from match_scorer import score_match

app = FastAPI(title="AI Job Placement Assistant")


@app.on_event("startup")
def startup() -> None:
    database.init_db()


class TextInput(BaseModel):
    text: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/parse-job", response_model=JobSchema)
def parse_job(payload: TextInput) -> JobSchema:
    try:
        return parse_job_description(payload.text)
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
