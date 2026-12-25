# One-time passcode login

A six-digit code is generated per email address, stored only as a digest, and expires after a short window. Verification checks the digest, the expiry time and the attempt count, so codes cannot be replayed indefinitely.
