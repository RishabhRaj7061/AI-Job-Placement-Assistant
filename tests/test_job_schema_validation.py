"""JobPosting validation: malformed LLM output must be rejected."""

import pytest
from pydantic import ValidationError

from job_schema import JobPosting


def test_required_skills_must_be_a_list():
    with pytest.raises(ValidationError):
        JobPosting(required_skills="Python")


def test_responsibilities_must_be_a_list():
    with pytest.raises(ValidationError):
        JobPosting(responsibilities=42)


def test_valid_job_data_is_accepted(sample_job_data):
    job = JobPosting(**sample_job_data)
    assert job.job_title == "Junior Python Developer"
    assert "Python" in job.required_skills
