"""JobPosting serialization round-trips for storage and display."""

import json

from job_schema import JobPosting


def test_model_dump_contains_all_fields(sample_job_data):
    data = JobPosting(**sample_job_data).model_dump()
    assert set(sample_job_data).issubset(data)
    assert data["company"] == "Example Tech Pvt Ltd"


def test_json_round_trip(sample_job_data):
    job = JobPosting(**sample_job_data)
    restored = JobPosting(**json.loads(job.model_dump_json()))
    assert restored == job
