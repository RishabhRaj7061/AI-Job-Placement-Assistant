import json
from pathlib import Path

import pytest

import auth

ROOT = Path(__file__).resolve().parents[1]


def test_valid_email():
    assert auth.valid_email("a@b.com")
    assert not auth.valid_email("a@b")
    assert not auth.valid_email("")


def test_otp_round_trip_and_hash_only():
    code, record = auth.new_otp("User@Example.com", now=1000, code="123456")
    assert code == "123456" and "123456" not in record.values()
    assert auth.verify_otp(record, "user@example.com", "123456", now=1001)


def test_otp_wrong_expired_and_attempt_limit():
    _, record = auth.new_otp("a@b.com", now=0, code="123456")
    assert not auth.verify_otp(record, "a@b.com", "000000", now=1)
    assert not auth.verify_otp(record, "a@b.com", "123456", now=auth.OTP_TTL + 1)
    for _ in range(auth.MAX_ATTEMPTS):
        auth.verify_otp(record, "a@b.com", "000000", now=1)
    assert not auth.verify_otp(record, "a@b.com", "123456", now=1)


class FakeSMTP:
    sent = []

    def __init__(self, host, port, timeout=None):
        self.host, self.port = host, port

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def login(self, user, password):
        self.user = user

    def send_message(self, msg):
        FakeSMTP.sent.append(msg)


def test_send_otp_uses_smtp():
    FakeSMTP.sent = []
    cfg = {"host": "smtp.gmail.com", "port": 465, "user": "me@gmail.com",
           "password": "app-password", "from": "me@gmail.com"}
    auth.send_otp("a@b.com", "123456", cfg, smtp_factory=FakeSMTP)
    assert FakeSMTP.sent[0]["To"] == "a@b.com"
    assert "123456" in FakeSMTP.sent[0].get_content()


def test_send_otp_uses_brevo_https():
    seen = {}

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def opener(req, timeout=None):
        seen["url"] = req.full_url
        seen["key"] = req.headers.get("Api-key")
        seen["body"] = json.loads(req.data)
        return Resp()

    cfg = {"from": "me@gmail.com", "brevo": "xkeysib-test"}
    auth.send_otp("a@b.com", "123456", cfg, http_opener=opener)
    assert seen["url"] == "https://api.brevo.com/v3/smtp/email"
    assert seen["key"] == "xkeysib-test"
    assert seen["body"]["to"] == [{"email": "a@b.com"}]
    assert "123456" in seen["body"]["textContent"]


def test_send_otp_requires_config():
    with pytest.raises(ValueError, match="BREVO_API_KEY"):
        auth.send_otp("a@b.com", "123456", {"user": None, "password": None})


def test_google_secrets_written_only_when_complete(tmp_path):
    path = tmp_path / "secrets.toml"
    assert not auth.ensure_google_secrets({"client_id": "x"}, str(path))
    cfg = {"client_id": "cid", "client_secret": "secret", "cookie_secret": "cookie",
           "redirect_uri": "https://example.com/oauth2callback"}
    assert auth.ensure_google_secrets(cfg, str(path))
    text = path.read_text()
    assert "[auth.google]" in text and "accounts.google.com" in text
    assert "microsoft" not in text.lower()


def test_no_microsoft_login_and_gmail_otp_present():
    app = (ROOT / "app.py").read_text()
    auth_src = (ROOT / "auth.py").read_text()
    assert "microsoft" not in (app + auth_src).lower()
    assert "render_auth" in app
    assert "Login with Gmail" in auth_src and "Send OTP" in auth_src
