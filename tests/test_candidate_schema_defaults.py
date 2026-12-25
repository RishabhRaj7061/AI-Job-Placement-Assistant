from job_schema import CandidateSchema


def test_candidate_defaults():
    candidate = CandidateSchema(name='Asha')
    assert candidate.skills == []
    assert candidate.experience_years in (0, 0.0, None)
