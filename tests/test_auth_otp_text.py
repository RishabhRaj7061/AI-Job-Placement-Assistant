from auth import _otp_text


def test_otp_text_contains_code():
    assert '123456' in _otp_text('123456')
