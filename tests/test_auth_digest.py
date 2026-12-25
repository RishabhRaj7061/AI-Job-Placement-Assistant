from auth import _digest


def test_digest_is_stable_and_case_insensitive():
    assert _digest('User@Example.com', '123456') == _digest('user@example.com', '123456')


def test_digest_changes_with_code():
    assert _digest('user@example.com', '123456') != _digest('user@example.com', '654321')
