"""Email OTP and Gmail (Google OIDC) login for the Streamlit app.

Configuration comes from environment variables (see AUTH_SETUP.md):
  BREVO_API_KEY                       preferred OTP sender (HTTPS API;
                                      Render free blocks outbound SMTP)
  SMTP_USER, SMTP_PASSWORD            sender mailbox (Gmail app password)
  SMTP_HOST, SMTP_PORT, SMTP_FROM     optional, default smtp.gmail.com:465
  GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, AUTH_COOKIE_SECRET
  AUTH_REDIRECT_URI                   optional, defaults to the Render URL
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import smtplib
import time
import urllib.request
from email.message import EmailMessage

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
OTP_TTL = 600  # seconds
MAX_ATTEMPTS = 5
GOOGLE_METADATA = "https://accounts.google.com/.well-known/openid-configuration"
DEFAULT_REDIRECT = "https://ai-job-placement-frontend-1wvp.onrender.com/oauth2callback"


def valid_email(email):
    return bool(EMAIL_RE.match((email or "").strip()))


def _digest(email, code):
    return hashlib.sha256(f"{email.strip().lower()}:{code}".encode()).hexdigest()


def new_otp(email, now=None, code=None):
    """Return (code_to_email, record_to_store); only the hash is stored."""
    code = code or f"{secrets.randbelow(1_000_000):06d}"
    record = {"email": email.strip().lower(), "hash": _digest(email, code),
              "expires": (time.time() if now is None else now) + OTP_TTL, "attempts": 0}
    return code, record


def verify_otp(record, email, code, now=None):
    if not record or record.get("attempts", 0) >= MAX_ATTEMPTS:
        return False
    if (time.time() if now is None else now) > record["expires"]:
        return False
    ok = record["email"] == (email or "").strip().lower() and hmac.compare_digest(
        record["hash"], _digest(email, (code or "").strip()))
    if not ok:
        record["attempts"] = record.get("attempts", 0) + 1
    return ok


def smtp_config(get):
    return {"host": get("SMTP_HOST") or "smtp.gmail.com", "port": int(get("SMTP_PORT") or 465),
            "user": get("SMTP_USER"), "password": get("SMTP_PASSWORD"),
            "from": get("SMTP_FROM") or get("SMTP_USER"), "brevo": get("BREVO_API_KEY")}


def _otp_text(code):
    return (f"Your AI Job Placement Assistant login code is {code}. "
            f"It expires in {OTP_TTL // 60} minutes.")


def send_otp(email, code, cfg, smtp_factory=None, http_opener=None):
    if cfg.get("brevo"):
        payload = {"sender": {"name": "AI Job Placement Assistant", "email": cfg["from"]},
                   "to": [{"email": email}], "subject": "Your login code",
                   "textContent": _otp_text(code)}
        req = urllib.request.Request(
            "https://api.brevo.com/v3/smtp/email", data=json.dumps(payload).encode(),
            headers={"api-key": cfg["brevo"], "Content-Type": "application/json"}, method="POST")
        opener = http_opener or urllib.request.urlopen
        with opener(req, timeout=20):
            pass
        return
    if not cfg.get("user") or not cfg.get("password"):
        raise ValueError("set BREVO_API_KEY, or SMTP_USER and SMTP_PASSWORD "
                         "(a Gmail app password)")
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = "Your login code", cfg["from"], email
    msg.set_content(_otp_text(code))
    factory = smtp_factory or (smtplib.SMTP_SSL if cfg["port"] == 465 else smtplib.SMTP)
    with factory(cfg["host"], cfg["port"], timeout=20) as server:
        if cfg["port"] != 465:
            server.starttls()
        server.login(cfg["user"], cfg["password"])
        server.send_message(msg)


def google_config(get):
    return {"client_id": get("GOOGLE_CLIENT_ID"), "client_secret": get("GOOGLE_CLIENT_SECRET"),
            "cookie_secret": get("AUTH_COOKIE_SECRET"),
            "redirect_uri": get("AUTH_REDIRECT_URI") or DEFAULT_REDIRECT}


def ensure_google_secrets(cfg, path=".streamlit/secrets.toml"):
    """Streamlit's st.login reads [auth] from secrets.toml; on Render only
    env vars exist, so materialize the file from them when complete."""
    if not all(cfg.get(k) for k in ("client_id", "client_secret", "cookie_secret")):
        return False
    try:
        existing = open(path).read() if os.path.exists(path) else ""
    except OSError:
        existing = ""
    if "[auth]" in existing:
        return True
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a") as f:
        f.write(f'\n[auth]\nredirect_uri = "{cfg["redirect_uri"]}"\n'
                f'cookie_secret = "{cfg["cookie_secret"]}"\n[auth.google]\n'
                f'client_id = "{cfg["client_id"]}"\nclient_secret = "{cfg["client_secret"]}"\n'
                f'server_metadata_url = "{GOOGLE_METADATA}"\n')
    return True


def _google_user(st):
    try:
        return st.user if st.user.is_logged_in else None
    except Exception:
        return None


def _has_auth_secrets(st):
    try:
        return "auth" in st.secrets
    except Exception:
        return False


def render_auth(st, get):
    """Login UI: Gmail (Google OIDC), Email OTP, or Guest. No fake logins."""
    google_ready = ensure_google_secrets(google_config(get)) or _has_auth_secrets(st)
    guser = _google_user(st)
    if guser is not None:
        st.session_state.user = getattr(guser, "email", None) or getattr(guser, "name", "Gmail user")
    st.subheader("Account")
    if st.session_state.get("user"):
        st.success(f"Signed in as {st.session_state.user}")
        if st.button("Log out", width="stretch"):
            st.session_state.user = None
            st.session_state.pop("otp_record", None)
            if guser is not None:
                st.logout()
            st.rerun()
        return
    if st.button("Login with Gmail", width="stretch"):
        if google_ready:
            st.login("google")
        else:
            st.error("Gmail login is not configured yet: set GOOGLE_CLIENT_ID, "
                     "GOOGLE_CLIENT_SECRET and AUTH_COOKIE_SECRET (see AUTH_SETUP.md).")
    st.caption("Sign in with a one-time code sent to your email")
    email = st.text_input("Email", key="auth_email", placeholder="you@example.com")
    if st.button("Send OTP", width="stretch"):
        if not valid_email(email):
            st.error("Enter a valid email address.")
        else:
            code, record = new_otp(email)
            try:
                send_otp(email.strip(), code, smtp_config(get))
            except Exception as exc:
                st.error(f"Could not send OTP: {exc}")
            else:
                st.session_state.otp_record = record
                st.success(f"OTP sent to {email.strip()}. It expires in 10 minutes.")
    if st.session_state.get("otp_record"):
        code = st.text_input("Enter OTP", key="auth_otp", max_chars=6)
        if st.button("Verify OTP and log in", width="stretch"):
            record = st.session_state.otp_record
            if verify_otp(record, email, code):
                st.session_state.user = record["email"]
                st.session_state.pop("otp_record", None)
                st.rerun()
            elif record["attempts"] >= MAX_ATTEMPTS:
                st.session_state.pop("otp_record", None)
                st.error("Too many wrong attempts. Request a new OTP.")
            else:
                st.error("Wrong or expired OTP. Check the code and try again.")
    if st.button("Continue as Guest", width="stretch"):
        st.session_state.user = "Guest"
        st.rerun()
