"""Simple, explainable skill-match scoring.

Score = 90% required skills + 10% preferred skills.
If a job lists no preferred skills, required skills count for 100%.
"""

from job_schema import CandidateSchema, JobSchema, MatchResult

ALIASES = {"js": "javascript", "ml": "machine learning", "py": "python"}


def _clean(skill: str) -> str:
    name = " ".join(skill.strip().lower().split())
    return ALIASES.get(name, name)


def _unique(skills: list[str]) -> list[str]:
    seen, result = set(), []
    for skill in skills:
        key = _clean(skill)
        if key and key not in seen:
            seen.add(key)
            result.append(skill.strip())
    return result


def score_match(job: JobSchema, candidate: CandidateSchema) -> MatchResult:
    candidate_skills = {_clean(s) for s in candidate.skills}
    required = _unique(job.required_skills)
    preferred = _unique(job.preferred_skills)
    matched = [s for s in required if _clean(s) in candidate_skills]
    missing = [s for s in required if _clean(s) not in candidate_skills]
    matched_preferred = [s for s in preferred if _clean(s) in candidate_skills]

    required_score = len(matched) / len(required) if required else 0
    if preferred:
        score = 90 * required_score + 10 * len(matched_preferred) / len(preferred)
    else:
        score = 100 * required_score
    score = round(score, 1)
    fit = "Strong fit" if score >= 75 else "Good fit" if score >= 50 else "Needs improvement"
    return MatchResult(
        candidate_name=candidate.name,
        role=job.role,
        score=score,
        fit=fit,
        matched_skills=matched,
        missing_skills=missing,
        matched_preferred_skills=matched_preferred,
    )


if __name__ == "__main__":
    demo_job = JobSchema(role="Python Developer", required_skills=["Python", "SQL"], preferred_skills=["FastAPI"])
    demo_candidate = CandidateSchema(name="Demo Candidate", skills=["python", "FastAPI"])
    print(score_match(demo_job, demo_candidate).model_dump())

# --- Soft skills: handled separately, never in score or missing ---
from soft_skills import is_soft_skill, split_skills

_orig_score_match = score_match

def score_match(job, candidate):
    technical_required, soft_required = split_skills(job.required_skills)
    technical_preferred, soft_preferred = split_skills(job.preferred_skills)
    soft = soft_required + [s for s in soft_preferred if s not in soft_required]
    tech_job = job.model_copy(update={'required_skills': technical_required, 'preferred_skills': technical_preferred})
    result = _orig_score_match(tech_job, candidate)
    resume_text = ' '.join(candidate.skills + [candidate.summary or '']).lower()
    found = []
    for s in soft:
        words = [w for w in _clean(s).replace('/', ' ').replace('-', ' ').split() if len(w) > 3]
        if words and any(w in resume_text for w in words):
            found.append(s)
    result.soft_skills = soft
    result.soft_skills_found = found
    result.missing_skills = [s for s in result.missing_skills if not is_soft_skill(s)]
    result.matched_skills = [s for s in result.matched_skills if not is_soft_skill(s)]
    result.matched_preferred_skills = [s for s in result.matched_preferred_skills if not is_soft_skill(s)]
    return result
