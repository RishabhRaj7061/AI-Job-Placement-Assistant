from job_schema import MatchResult


def test_match_result_round_trip():
    result = MatchResult(score=90, fit='Strong fit', matched_skills=['Python'], missing_skills=[])
    assert result.model_dump()['score'] == 90
