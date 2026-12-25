from auth import valid_email


def test_accepts_normal_address():
    assert valid_email('user@example.com')


def test_rejects_missing_domain_suffix():
    assert not valid_email('user@example')


def test_rejects_spaces():
    assert not valid_email('user name@example.com')
