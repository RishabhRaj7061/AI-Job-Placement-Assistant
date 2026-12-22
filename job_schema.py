"""One shared shape for a job and a candidate.

The LLM parser, FastAPI backend, scorer and Streamlit UI all use these
Pydantic models, so a field means the same thing everywhere.
"""

from pydantic import BaseModel, Field


class JobSchema(BaseModel):
    role: str = "Unknown role"
    company_name: str | None = None
    location: str | None = None
    salary: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None


class CandidateSchema(BaseModel):
    name: str = "Unknown candidate"
    email: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience_years: float | None = None
    education: str | None = None


class MatchRequest(BaseModel):
    job: JobSchema
    candidate: CandidateSchema


class MatchResult(BaseModel):
    candidate_name: str
    role: str
    score: float
    fit: str
    matched_skills: list[str]
    missing_skills: list[str]
    matched_preferred_skills: list[str] = Field(default_factory=list)
