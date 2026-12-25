from auth import new_otp, verify_otp


def test_verify_accepts_fresh_code():
    code, record = new_otp('user@example.com', 1000)
    assert verify_otp(record, 'User@Example.com', code, 1001)


def test_verify_rejects_wrong_code():
    code, record = new_otp('user@example.com', 1000)
    wrong = '000000' if code != '000000' else '111111'
    assert not verify_otp(record, 'user@example.com', wrong, 1001)
