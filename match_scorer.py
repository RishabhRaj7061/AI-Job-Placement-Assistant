"""Job-match scoring for the AI Job Placement Assistant.

Compares a candidate's skills with the skills required by a job and
reports a match percentage, the matched and missing skills, and a
simple fit label. Skill comparison is case-insensitive and ignores
extra whitespace, so values extracted by ``job_parser.py`` can be
passed in directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from job_schema import JobSchema


@dataclass(frozen=True)
class MatchResult:
    """Result of comparing candidate skills against job requirements."""

    match_percentage: float
    matched_skills: list[str]
    missing_skills: list[str]
    fit_label: str


def _normalize(skill: str) -> str:
    """Return a comparable form of a skill name."""
    return " ".join(skill.strip().lower().split())


def _dedupe(skills: Iterable[str]) -> list[str]:
    """Drop blank/duplicate skills, keeping the first spelling seen."""
    seen: set[str] = set()
    unique: list[str] = []
    for skill in skills:
        key = _normalize(skill)
        if key and key not in seen:
            seen.add(key)
            unique.append(skill.strip())
    return unique


def _fit_label(match_percentage: float) -> str:
    """Map a match percentage to a human-readable fit label."""
    if match_percentage >= 75:
        return "Strong fit"
    if match_percentage >= 50:
        return "Good fit"
    if match_percentage >= 25:
        return "Partial fit"
    return "Low fit"


def score_skill_match(
    candidate_skills: Iterable[str],
    required_skills: Iterable[str],
) -> MatchResult:
    """Score how well a candidate's skills cover a job's requirements.

    Args:
        candidate_skills: Skills the candidate has (e.g. from a resume).
        required_skills: Skills the job asks for.

    Returns:
        A ``MatchResult`` with the percentage of required skills the
        candidate has, which skills matched, which are missing, and a
        fit label. If the job lists no required skills, the match is
        reported as 100% because there is nothing to miss.
    """
    required = _dedupe(required_skills)
    candidate_keys = {_normalize(skill) for skill in candidate_skills}

    matched = [skill for skill in required if _normalize(skill) in candidate_keys]
    missing = [skill for skill in required if _normalize(skill) not in candidate_keys]

    if required:
        percentage = round(len(matched) / len(required) * 100, 1)
    else:
        percentage = 100.0

    return MatchResult(
        match_percentage=percentage,
        matched_skills=matched,
        missing_skills=missing,
        fit_label=_fit_label(percentage),
    )


def score_candidate_for_job(
    candidate_skills: Iterable[str],
    job: JobSchema,
) -> MatchResult:
    """Score a candidate against a parsed ``JobSchema`` job."""
    return score_skill_match(candidate_skills, job.required_skills)


if __name__ == "__main__":
    demo_job = JobSchema(
        job_title="Python Developer",
        company_name="Example Corp",
        required_skills=["Python", "FastAPI", "SQL", "Docker"],
        experience_required="1+ years",
        location="Remote",
    )
    result = score_candidate_for_job(
        ["python", "FastAPI", "Streamlit", "Git"],
        demo_job,
    )
    print(f"Match: {result.match_percentage}% ({result.fit_label})")
    print(f"Matched skills: {', '.join(result.matched_skills) or 'none'}")
    print(f"Missing skills: {', '.join(result.missing_skills) or 'none'}")
