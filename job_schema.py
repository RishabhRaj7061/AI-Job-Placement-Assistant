"""One shared shape for a job and a candidate."""
import re
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


def _coerce_skill_list(value: Any) -> Any:
    if value is None:
        return []
    if isinstance(value, str):
        return [s.strip() for s in re.split(r"[,;\n]+", value) if s.strip()]
    if isinstance(value, (list, tuple, set)):
        skills: list[str] = []
        for item in value:
            if item is None:
                continue
            skills.extend(_coerce_skill_list(item) if isinstance(item, str) else [str(item)])
        return skills
    return value


def _coerce_years(value: Any) -> Any:
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        match = re.search(r"\d+(?:\.\d+)?", value)
        return float(match.group()) if match else None
    return value


def _coerce_text(value: Any, fallback: str) -> str:
    text = value.strip() if isinstance(value, str) else ""
    return text or fallback


class JobSchema(BaseModel):
    role: str = "Unknown role"
    company_name: str | None = None
    location: str | None = None
    salary: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    responsibilities: list[str] = Field(default_factory=list)
    employment_type: str | None = None
    description: str | None = None

    @field_validator("role", mode="before")
    @classmethod
    def _role(cls, value: Any) -> str:
        return _coerce_text(value, "Unknown role")

    @field_validator("required_skills", "preferred_skills", "responsibilities", mode="before")
    @classmethod
    def _skills(cls, value: Any) -> Any:
        return _coerce_skill_list(value)

    @field_validator("minimum_experience", mode="before")
    @classmethod
    def _exp(cls, value: Any) -> Any:
        return _coerce_years(value)


class CandidateSchema(BaseModel):
    name: str = "Unknown candidate"
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    summary: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience_years: float | None = None
    education: str | None = None
    links: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, value: Any) -> str:
        return _coerce_text(value, "Unknown candidate")

    @field_validator("education", mode="before")
    @classmethod
    def _education(cls, value: Any) -> Any:
        if isinstance(value, (list, tuple)):
            return ", ".join(str(v) for v in value if v) or None
        return value

    @field_validator("skills", "links", "projects", "certifications", mode="before")
    @classmethod
    def _skills(cls, value: Any) -> Any:
        return _coerce_skill_list(value)

    @field_validator("experience_years", mode="before")
    @classmethod
    def _exp(cls, value: Any) -> Any:
        return _coerce_years(value)


class MatchRequest(BaseModel):
    job: JobSchema
    candidate: CandidateSchema


class MatchResult(BaseModel):
    candidate_name: str = "Unknown candidate"
    role: str = "Unknown role"
    company_name: str | None = None
    score: float = 0.0
    fit: str = ""
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    soft_skills_found: list[str] = Field(default_factory=list)
    matched_preferred_skills: list[str] = Field(default_factory=list)
    summary: str = ""

    @model_validator(mode="before")
    @classmethod
    def _aliases(cls, value: Any) -> Any:
        if isinstance(value, dict):
            value = dict(value)
            value.setdefault("role", value.pop("job_role", None))
            value.setdefault("candidate_name", value.pop("name", None))
            value.setdefault("matched_preferred_skills",
                             value.pop("preferred_matched_skills", []))
        return value

    @field_validator("candidate_name", mode="before")
    @classmethod
    def _candidate_name(cls, value: Any) -> str:
        return _coerce_text(value, "Unknown candidate")

    @field_validator("role", mode="before")
    @classmethod
    def _job_role(cls, value: Any) -> str:
        return _coerce_text(value, "Unknown role")

    @property
    def job_role(self) -> str:
        return self.role

    @property
    def name(self) -> str:
        return self.candidate_name
