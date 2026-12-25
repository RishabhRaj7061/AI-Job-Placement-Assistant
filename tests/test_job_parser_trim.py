from job_parser import _trim


def test_trim_limits_length():
    assert len(_trim('x' * 5000, 100)) <= 100


def test_trim_keeps_short_text():
    assert _trim('hello', 100) == 'hello'
