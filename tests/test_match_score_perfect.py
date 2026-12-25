from job_schema import CandidateSchema, JobSchema
from match_scorer import score_match


def test_perfect_match_scores_100():
    job = JobSchema(role='Dev', required_skills=['Python', 'SQL'], preferred_skills=['AWS'])
    result = score_match(job, CandidateSchema(name='A', skills=['Python', 'SQL', 'AWS']))
    assert result.score == 100
    assert result.fit == 'Strong fit'
    assert result.missing_skills == []
