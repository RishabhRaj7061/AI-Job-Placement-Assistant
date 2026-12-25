import json

from job_schema import JobSchema

job = JobSchema(role='Data Analyst', required_skills=['SQL', 'Excel'])
print(json.dumps(job.model_dump(), indent=2))
