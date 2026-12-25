from auth import new_otp


def test_otp_is_six_digits_with_expiry():
    code, record = new_otp('user@example.com', 1000)
    assert len(code) == 6 and code.isdigit()
    assert record['expires'] > 1000
    assert record['attempts'] == 0
