from match_scorer import _clean


def test_clean_lowercases_and_strips():
    assert _clean('  Python ') == 'python'


def test_clean_collapses_spaces():
    assert _clean('Machine   Learning') == 'machine learning'
