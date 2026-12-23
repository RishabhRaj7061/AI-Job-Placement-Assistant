import ast
import json
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import auth  # noqa: E402


def test_valid_email():
    assert auth.valid_email("user@example.com")
    assert not auth.valid_email("not-an-email")
    assert not auth.valid_email("a@b")
    assert not auth.valid_email("")


@pytest.mark.parametrize("bad", [None, 123, "", "  ", "a b@c.com", "@b.com", "a@.com"])
def test_valid_email_rejects_garbage(bad):
    assert not auth.valid_email(bad)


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


@pytest.mark.parametrize("record", [None, "x", {}, {"attempts": "many"},
                                    {"expires": "never", "attempts": 0},
                                    {"expires": 9999999999, "attempts": 0}])
def test_verify_otp_malformed_record_never_crashes(record):
    assert not auth.verify_otp(record, None, None, now=1)


class FakeSMTP:
    sent = []
    def __init__(self, host, port, timeout=None):
        self.host, self.port = host, port
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False
    def starttls(self):
        pass
    def login(self, user, password):
        self.user = user
    def send_message(self, msg):
        FakeSMTP.sent.append(msg)


def test_send_otp_uses_smtp():
    FakeSMTP.sent.clear()
    cfg = {"host": "smtp.gmail.com", "port": 465, "user": "sender@gmail.com",
           "password": "app-password", "from": "sender@gmail.com"}
    auth.send_otp("a@b.com", "123456", cfg, smtp_factory=FakeSMTP)
    assert len(FakeSMTP.sent) == 1
    assert "123456" in FakeSMTP.sent[0].get_content()


def test_send_otp_missing_config_errors():
    cfg = auth.smtp_config({}.get)
    with pytest.raises(ValueError, match="BREVO_API_KEY"):
        auth.send_otp("a@b.com", "123456", cfg, smtp_factory=FakeSMTP)


def test_send_otp_via_brevo_https():
    seen = {}
    class Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
    def opener(req, timeout=None):
        seen["url"] = req.full_url
        seen["key"] = req.headers.get("Api-key")
        seen["body"] = json.loads(req.data)
        return Resp()
    cfg = {"brevo": "test-key", "from": "sender@gmail.com"}
    auth.send_otp("a@b.com", "123456", cfg, http_opener=opener)
    assert seen["url"] == "https://api.brevo.com/v3/smtp/email"
    assert seen["key"] == "test-key"
    assert seen["body"]["to"] == [{"email": "a@b.com"}]
    assert "123456" in seen["body"]["textContent"]


def test_config_getter_raising_and_bad_port():
    def boom(name):
        raise RuntimeError("env broken")
    assert auth.smtp_config(boom)["port"] == 465
    assert auth.google_config(boom)["client_id"] is None
    env = {"SMTP_PORT": "not-a-port", "SMTP_USER": " a@b.com "}
    cfg = auth.smtp_config(env.get)
    assert cfg["port"] == 465 and cfg["user"] == "a@b.com"


def test_send_otp_invalid_email_and_bad_cfg():
    with pytest.raises(ValueError):
        auth.send_otp("not-an-email", "123456", {"brevo": "k", "from": "a@b.com"})
    with pytest.raises(ValueError):
        auth.send_otp("a@b.com", "123456", None)
    with pytest.raises(ValueError):
        auth.send_otp("a@b.com", "123456", {"brevo": "k", "from": "bad"})


def test_send_otp_brevo_http_error_is_friendly():
    def opener(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", None, None)
    with pytest.raises(ValueError, match="HTTP 401"):
        auth.send_otp("a@b.com", "123456", {"brevo": "secret-key", "from": "s@b.com"},
                      http_opener=opener)


def test_send_otp_smtp_failure_is_friendly():
    def factory(host, port, timeout=None):
        raise OSError("network unreachable")
    cfg = {"host": "smtp.gmail.com", "port": 465, "user": "u@b.com",
           "password": "pw", "from": "u@b.com"}
    with pytest.raises(ValueError, match="SMTP"):
        auth.send_otp("a@b.com", "123456", cfg, smtp_factory=factory)


def test_google_secrets_materialized_from_env(tmp_path):
    path = tmp_path / ".streamlit" / "secrets.toml"
    cfg = {"client_id": "cid", "client_secret": "csecret",
           "cookie_secret": "cookie", "redirect_uri": "https://x.example/oauth2callback"}
    assert auth.ensure_google_secrets(cfg, str(path))
    text = path.read_text()
    assert "[auth.google]" in text and "cid" in text
    assert not auth.ensure_google_secrets({"client_id": "only"}, str(path))


def test_ensure_google_secrets_rejects_injection_and_bad_input(tmp_path):
    bad = {"client_id": 'x"\n[auth]\n', "client_secret": "s",
           "cookie_secret": "c", "redirect_uri": "https://x/cb"}
    assert not auth.ensure_google_secrets(bad, str(tmp_path / "s.toml"))
    assert not auth.ensure_google_secrets(None, str(tmp_path / "s.toml"))
    assert not auth.ensure_google_secrets({}, str(tmp_path / "s.toml"))


class FakeState(dict):
    __getattr__ = dict.get
    def __setattr__(self, k, v):
        self[k] = v


class FakeSt:
    def __init__(self, clicks=(), email="", otp=""):
        self.session_state, self.clicks = FakeState(), set(clicks)
        self.email, self.otp = email, otp
        self.errors, self.successes = [], []
    @property
    def user(self):
        raise RuntimeError("no auth")
    @property
    def secrets(self):
        raise RuntimeError("no secrets")
    def subheader(self, *a): pass
    def caption(self, *a): pass
    def error(self, m): self.errors.append(m)
    def success(self, m): self.successes.append(m)
    def button(self, label, **kw):
        return label in self.clicks
    def text_input(self, label, **kw):
        return self.otp if label == "Enter OTP" else self.email
    def login(self, *a): raise RuntimeError("oidc down")
    def logout(self): raise RuntimeError("oidc down")
    def rerun(self): pass


def test_render_auth_no_config_no_crash():
    st = FakeSt(clicks={"Login with Gmail", "Send OTP"}, email="bad")
    auth.render_auth(st, {}.get)
    assert any("not configured" in e for e in st.errors)
    assert any("valid email" in e for e in st.errors)


def test_render_auth_malformed_session_and_wrong_otp():
    st = FakeSt()
    st.session_state.otp_record = "garbage"
    auth.render_auth(st, {}.get)
    assert "otp_record" not in st.session_state
    st = FakeSt(clicks={"Verify OTP and log in"}, email="a@b.com", otp="000000")
    _, record = auth.new_otp("a@b.com", code="123456")
    st.session_state.otp_record = record
    auth.render_auth(st, {}.get)
    assert any("Wrong or expired" in e for e in st.errors)


def test_render_auth_login_and_logout_failures(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    env = {"GOOGLE_CLIENT_ID": "i", "GOOGLE_CLIENT_SECRET": "s",
           "AUTH_COOKIE_SECRET": "c"}
    st = FakeSt(clicks={"Login with Gmail"})
    auth.render_auth(st, env.get)
    assert any("failed to start" in e for e in st.errors)
    st = FakeSt(clicks={"Log out"})
    st.session_state.user = "a@b.com"
    auth.render_auth(st, {}.get)


def test_relevant_jobs_is_top_level():
    tree = ast.parse((ROOT / "app.py").read_text())
    names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    assert "relevant_jobs" in names and "auth_bar" in names


def test_no_microsoft_login_left():
    for name in ("app.py", "auth.py"):
        text = (ROOT / name).read_text().lower()
        assert "microsoft" not in text
        assert "login with gmail" in (ROOT / "auth.py").read_text().lower()
