"""Email OTP and Gmail (Google OIDC) login for the Streamlit app.

Configuration comes from environment variables (see AUTH_SETUP.md):
  BREVO_API_KEY                       preferred OTP sender (HTTPS API;
                                      Render free blocks outbound SMTP)
  SMTP_USER, SMTP_PASSWORD            sender mailbox (Gmail app password)
  SMTP_HOST, SMTP_PORT, SMTP_FROM     optional, default smtp.gmail.com:465
  GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, AUTH_COOKIE_SECRET
  AUTH_REDIRECT_URI                   optional, defaults to the Render URL

Crash-proof: bad config, malformed session state and provider errors are
reported to the user instead of raising into the Streamlit app.
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import smtplib
import time
import urllib.error
import urllib.request
from email.message import EmailMessage

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
OTP_TTL = 600  # seconds
MAX_ATTEMPTS = 5
GOOGLE_METADATA = "https://accounts.google.com/.well-known/openid-configuration"
DEFAULT_REDIRECT = "https://ai-job-placement-frontend-1wvp.onrender.com/oauth2callback"


def _clean(value):
    return value.strip() if isinstance(value, str) else ""


def valid_email(email):
    return bool(EMAIL_RE.match(_clean(email)))


def _digest(email, code):
    return hashlib.sha256(f"{_clean(email).lower()}:{code}".encode()).hexdigest()


def new_otp(email, now=None, code=None):

    code = code or f"{secrets.randbelow(1_000_000):06d}"
    record = {"email": _clean(email).lower(), "hash": _digest(email, code),
              "expires": (time.time() if now is None else now) + OTP_TTL, "attempts": 0}
    return code, record


def verify_otp(record, email, code, now=None):
    try:
        if not isinstance(record, dict) or int(record.get("attempts", 0)) >= MAX_ATTEMPTS:
            return False
        if (time.time() if now is None else now) > float(record["expires"]):
            return False
        ok = record.get("email") == _clean(email).lower() and hmac.compare_digest(
            str(record.get("hash", "")), _digest(email, _clean(code)))
        if not ok:
            record["attempts"] = int(record.get("attempts", 0)) + 1
        return ok
    except Exception:
        return False


def _safe(get, name):
    try:
        value = get(name)
    except Exception:
        return None
    return value.strip() if isinstance(value, str) and value.strip() else None


def smtp_config(get):
    try:
        port = int(_safe(get, "SMTP_PORT") or 465)
    except (TypeError, ValueError):
        port = 465
    return {"host": _safe(get, "SMTP_HOST") or "smtp.gmail.com", "port": port,
            "user": _safe(get, "SMTP_USER"), "password": _safe(get, "SMTP_PASSWORD"),
            "from": _safe(get, "SMTP_FROM") or _safe(get, "SMTP_USER"),
            "brevo": _safe(get, "BREVO_API_KEY")}


def _otp_text(code):
    return (f"Your AI Job Placement Assistant login code is {code}. "
            f"It expires in {OTP_TTL // 60} minutes.")


def send_otp(email, code, cfg, smtp_factory=None, http_opener=None):
    email = _clean(email)
    if not valid_email(email):
        raise ValueError("enter a valid email address")
    cfg = cfg if isinstance(cfg, dict) else {}
    if cfg.get("brevo"):
        if not valid_email(cfg.get("from") or ""):
            raise ValueError("set SMTP_USER to the verified Brevo sender email")
        payload = {"sender": {"name": "AI Job Placement Assistant", "email": cfg["from"]},
                   "to": [{"email": email}], "subject": "Your login code",
                   "textContent": _otp_text(code)}
        req = urllib.request.Request(
            "https://api.brevo.com/v3/smtp/email", data=json.dumps(payload).encode(),
            headers={"api-key": cfg["brevo"], "Content-Type": "application/json"}, method="POST")
        opener = http_opener or urllib.request.urlopen
        try:
            with opener(req, timeout=20):
                pass
        except urllib.error.HTTPError as exc:
            raise ValueError(f"email provider rejected the request (HTTP {exc.code}); "
                             "check BREVO_API_KEY and the verified sender") from None
        except Exception:
            raise ValueError("could not reach the email provider; try again") from None
        return
    if not cfg.get("user") or not cfg.get("password"):
        raise ValueError("set BREVO_API_KEY, or SMTP_USER and SMTP_PASSWORD "
                         "(a Gmail app password)")
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = "Your login code", cfg["from"], email
    msg.set_content(_otp_text(code))
    factory = smtp_factory or (smtplib.SMTP_SSL if cfg.get("port") == 465 else smtplib.SMTP)
    try:
        with factory(cfg.get("host") or "smtp.gmail.com", cfg.get("port") or 465,
                     timeout=20) as server:
            if cfg.get("port") != 465:
                server.starttls()
            server.login(cfg["user"], cfg["password"])
            server.send_message(msg)
    except Exception:
        raise ValueError("could not send email via SMTP; check SMTP settings "
                         "(Render free blocks outbound SMTP, use BREVO_API_KEY)") from None


def google_config(get):
    return {"client_id": _safe(get, "GOOGLE_CLIENT_ID"),
            "client_secret": _safe(get, "GOOGLE_CLIENT_SECRET"),
            "cookie_secret": _safe(get, "AUTH_COOKIE_SECRET"),
            "redirect_uri": _safe(get, "AUTH_REDIRECT_URI") or DEFAULT_REDIRECT}


def ensure_google_secrets(cfg, path=".streamlit/secrets.toml"):
    """Streamlit's st.login reads [auth] from secrets.toml; on Render only
    env vars exist, so materialize the file from them when complete."""
    try:
        if not isinstance(cfg, dict) or not all(
                cfg.get(k) for k in ("client_id", "client_secret", "cookie_secret")):
            return False
        if any('"' in str(v) or "\n" in str(v) for v in cfg.values()):
            return False
        existing = open(path).read() if os.path.exists(path) else ""
        if "[auth]" in existing:
            return True
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "a") as f:
            f.write(f'\n[auth]\nredirect_uri = "{cfg["redirect_uri"]}"\n'
                    f'cookie_secret = "{cfg["cookie_secret"]}"\n[auth.google]\n'
                    f'client_id = "{cfg["client_id"]}"\nclient_secret = "{cfg["client_secret"]}"\n'
                    f'server_metadata_url = "{GOOGLE_METADATA}"\n')
        return True
    except Exception:
        return False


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


def _button(st, label):
    try:
        return st.button(label, width="stretch")
    except TypeError:  # older Streamlit without width=
        return st.button(label, use_container_width=True)


def render_top_bar(st, get):
    """Apple-style translucent dark nav. Light only; Log out kept."""
    state = st.session_state
    guser = _google_user(st)
    if guser and not state.get("user"):
        state.user = getattr(guser, "email", None) or getattr(guser, "name", None)
    user = state.get("user")
    # One nav row: title | Match Jobs History | ONE pill. The pill is the
    # real Log out button when signed in/guest, a static Sign in pill when
    # logged out. No separate/fixed duplicate button anywhere.
    with st.container(key="topnav"):
        title, links, pill = st.columns([2.6, 2.2, 1.1], vertical_alignment="center")
        title.markdown("**AI Job Placement**")
        links.markdown(
            '<div style="text-align:right">Match&nbsp;&nbsp;&nbsp;Jobs'
            '&nbsp;&nbsp;&nbsp;History</div>', unsafe_allow_html=True)
        if user:
            if pill.button("Log out", key="logout_btn"):
                state.pop("user", None)
                state.pop("welcomed", None)
                if guser:
                    st.logout()
                st.rerun()
        else:
            pill.markdown(
                '<div style="text-align:right"><span style="display:inline-block;'
                'white-space:nowrap;background:#0071e3;color:#fff;'
                'padding:5px 11px;border-radius:999px;font-size:12px">'
                'Sign in</span></div>',
                unsafe_allow_html=True)


def render_auth(st, get):

    try:
        google_ready = ensure_google_secrets(google_config(get)) or _has_auth_secrets(st)
    except Exception:
        google_ready = False
    guser = _google_user(st)
    state = st.session_state
    if guser is not None:
        state.user = getattr(guser, "email", None) or getattr(guser, "name", "Gmail user")
    if state.get("user"):
        return
    st.subheader("Account")
    if _button(st, "Login with Gmail"):
        if google_ready:
            try:
                st.login("google")
            except Exception:
                st.error("Gmail login failed to start. Check GOOGLE_CLIENT_ID, "
                         "GOOGLE_CLIENT_SECRET, AUTH_COOKIE_SECRET and the "
                         "redirect URI in Google Cloud (see AUTH_SETUP.md).")
        else:
            st.error("Gmail login is not configured yet: set GOOGLE_CLIENT_ID, "
                     "GOOGLE_CLIENT_SECRET and AUTH_COOKIE_SECRET (see AUTH_SETUP.md).")
    st.caption("Sign in with a one-time code sent to your email")
    email = st.text_input("Email", key="auth_email", placeholder="you@example.com")
    if _button(st, "Send OTP"):
        if not valid_email(email):
            st.error("Enter a valid email address.")
        else:
            code, record = new_otp(email)
            try:
                send_otp(_clean(email), code, smtp_config(get))
            except Exception as exc:
                st.error(f"Could not send OTP: {exc}")
            else:
                state.otp_record = record
                st.success(f"OTP sent to {_clean(email)}. It expires in 10 minutes.")
    record = state.get("otp_record")
    if record is not None and not isinstance(record, dict):
        state.pop("otp_record", None)
        record = None
    if record:
        code = st.text_input("Enter OTP", key="auth_otp", max_chars=6)
        if _button(st, "Verify OTP and log in"):
            if verify_otp(record, email, code):
                state.user = record.get("email")
                state.pop("otp_record", None)
                st.rerun()
            elif int(record.get("attempts", 0) or 0) >= MAX_ATTEMPTS:
                state.pop("otp_record", None)
                st.error("Too many wrong attempts. Request a new OTP.")
            else:
                st.error("Wrong or expired OTP. Check the code and try again.")
    if _button(st, "Continue as Guest"):
        state.user = "Guest"
        st.rerun()
