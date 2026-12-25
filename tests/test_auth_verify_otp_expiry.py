from auth import new_otp, verify_otp


def test_expired_code_is_rejected():
    code, record = new_otp('user@example.com', 1000)
    assert not verify_otp(record, 'user@example.com', code, record['expires'] + 1)
