"""One shared shape for a job and a candidate.

The LLM parser, FastAPI backend, scorer and Streamlit UI all use these
Pydantic models, so a field means the same thing everywhere.
"""

import re
from typing import Any

from pydantic import BaseModel, Field, field_validator


def _coerce_skill_list(value: Any) -> Any:
    """Accept a skill list, or a string like "Docker, AWS", from the LLM."""
    if value is None:
        return []
    if isinstance(value, str):
        return [skill.strip() for skill in re.split(r"[,;\n]+", value) if skill.strip()]
    if isinstance(value, (list, tuple, set)):
        skills: list[str] = []
        for item in value:
            skills.extend(_coerce_skill_list(item) if isinstance(item, str) else [item])
        return skills
    return value


def _coerce_years(value: Any) -> Any:
    """Accept years as a number, or a string like "2 years" / "2+ years"."""
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        match = re.search(r"\d+(?:\.\d+)?", value)
        return float(match.group()) if match else None
    return value


class JobSchema(BaseModel):
    role: str = "Unknown role"
    company_name: str | None = None
    location: str | None = None
    salary: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None

    @field_validator("required_skills", "preferred_skills", mode="before")
    @classmethod
    def _skills_to_list(cls, value: Any) -> Any:
        return _coerce_skill_list(value)

    @field_validator("minimum_experience", mode="before")
    @classmethod
    def _experience_to_years(cls, value: Any) -> Any:
        return _coerce_years(value)


class CandidateSchema(BaseModel):
    name: str = "Unknown candidate"
    email: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience_years: float | None = None
    education: str | None = None

    @field_validator("skills", mode="before")
    @classmethod
    def _skills_to_list(cls, value: Any) -> Any:
        return _coerce_skill_list(value)

    @field_validator("experience_years", mode="before")
    @classmethod
    def _experience_to_years(cls, value: Any) -> Any:
        return _coerce_years(value)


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
