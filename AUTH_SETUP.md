# Login setup (Email OTP + Login with Gmail)

Login is implemented in `auth.py`. It needs these environment variables on the
**frontend** service (`ai-job-placement-frontend` on Render -> Environment),
then a redeploy. Never commit the secret values.

## Email OTP

1. In the sender Gmail account, enable 2-Step Verification, then create an
   App Password: Google Account -> Security -> App passwords.
2. Set `SMTP_USER` = sender Gmail address.
3. Set `SMTP_PASSWORD` = the 16-character app password (not the Gmail password).

Optional: `SMTP_HOST` (default `smtp.gmail.com`), `SMTP_PORT` (default `465`),
`SMTP_FROM` (default `SMTP_USER`).

## Login with Gmail

1. Google Cloud Console -> APIs & Services -> Credentials -> Create credentials
   -> OAuth client ID -> Web application.
2. Authorized redirect URI:
   `https://ai-job-placement-frontend.onrender.com/oauth2callback`
   (for local dev also add `http://localhost:8501/oauth2callback` and set
   `AUTH_REDIRECT_URI=http://localhost:8501/oauth2callback`).
3. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` from that client.
4. Set `AUTH_COOKIE_SECRET` to any long random string.

Until these are set, the app shows a clear "not configured" message instead of
pretending to log in. Microsoft login has been removed.
