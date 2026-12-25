from job_schema import CandidateSchema, JobSchema
from match_scorer import score_match


def test_no_skills_scores_zero():
    job = JobSchema(role='Dev', required_skills=['Python', 'SQL'])
    result = score_match(job, CandidateSchema(name='A', skills=[]))
    assert result.score == 0
    assert result.missing_skills == ['Python', 'SQL']
