from auth import valid_email

for address in ['user@example.com', 'not-an-email', 'a@b']:
    print(address, valid_email(address))
