from match_scorer import _unique


def test_unique_deduplicates_case_insensitively():
    assert _unique(['Python', 'python', ' SQL ', '']) == ['Python', 'SQL']
