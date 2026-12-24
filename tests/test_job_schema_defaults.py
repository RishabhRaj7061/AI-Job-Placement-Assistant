"""JobPosting defaults: missing LLM fields must not crash the app."""

from job_schema import JobPosting


def test_empty_job_uses_safe_defaults():
    job = JobPosting()
    assert job.job_title == "Not specified"
    assert job.company == "Not specified"
    assert job.location == "Not specified"
    assert job.experience_required == "Not specified"
    assert job.salary_range == "Not disclosed"
    assert job.education == "Not specified"


def test_list_fields_default_to_empty_lists():
    job = JobPosting()
    assert job.required_skills == []
    assert job.preferred_skills == []
    assert job.responsibilities == []


def test_default_lists_are_not_shared_between_instances():
    first, second = JobPosting(), JobPosting()
    first.required_skills.append("Python")
    assert second.required_skills == []
