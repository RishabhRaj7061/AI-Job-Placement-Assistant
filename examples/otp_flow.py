from auth import new_otp, verify_otp

code, record = new_otp('user@example.com', 1000)
print('code length:', len(code))
print('verified:', verify_otp(record, 'user@example.com', code, 1001))
