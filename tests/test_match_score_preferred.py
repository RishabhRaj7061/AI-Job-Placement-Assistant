from job_schema import CandidateSchema, JobSchema
from match_scorer import score_match


def test_missing_preferred_skill_only_costs_bonus():
    job = JobSchema(role='Dev', required_skills=['Python', 'SQL'], preferred_skills=['AWS'])
    result = score_match(job, CandidateSchema(name='A', skills=['Python', 'SQL']))
    assert result.score == 90
