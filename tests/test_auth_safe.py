from auth import _safe


def test_safe_reads_value():
    assert _safe(lambda key: {'SMTP_HOST': 'mail.example.com'}.get(key), 'SMTP_HOST') == 'mail.example.com'


def test_safe_missing_is_none():
    assert _safe(lambda key: None, 'SMTP_HOST') is None
