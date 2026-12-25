from parsed_card import _empty


def test_empty_values():
    assert _empty(None)
    assert _empty([])


def test_present_value_is_not_empty():
    assert not _empty('Python')
