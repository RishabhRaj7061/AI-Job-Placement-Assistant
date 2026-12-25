from job_schema import CandidateSchema, JobSchema
from match_scorer import score_match


def test_partial_match_reports_missing():
    job = JobSchema(role='Dev', required_skills=['Python', 'SQL'], preferred_skills=['AWS'])
    result = score_match(job, CandidateSchema(name='A', skills=['python']))
    assert result.score == 45
    assert result.missing_skills == ['SQL']
