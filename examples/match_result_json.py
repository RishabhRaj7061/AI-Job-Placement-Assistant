import json

from job_schema import MatchResult

result = MatchResult(score=90, fit='Strong fit', matched_skills=['Python'], missing_skills=['AWS'])
print(json.dumps(result.model_dump(), indent=2))
