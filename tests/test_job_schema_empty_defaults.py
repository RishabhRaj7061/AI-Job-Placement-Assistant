from job_schema import JobSchema


def test_job_defaults_are_empty():
    job = JobSchema(role='Dev')
    assert job.required_skills == []
    assert job.preferred_skills == []
