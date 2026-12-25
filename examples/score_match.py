from job_schema import CandidateSchema, JobSchema
from match_scorer import score_match

job = JobSchema(role='Backend Developer', required_skills=['Python', 'SQL'], preferred_skills=['AWS'])
candidate = CandidateSchema(name='Asha', skills=['Python', 'SQL'])
result = score_match(job, candidate)
print(result.score, result.fit, result.missing_skills)
