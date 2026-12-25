from auth import _clean


def test_clean_strips_whitespace():
    assert _clean('  User@Example.COM ') == 'User@Example.COM'


def test_clean_none_is_empty():
    assert _clean(None) == ''
