"""Google Docs/Drive link tests. No network: a fake getter is injected."""

import pytest
from fastapi.testclient import TestClient

import main
from google_docs import fetch_google_doc_text, google_export_url


class FakeResponse:
    def __init__(self, status_code=200, text="", content_type="text/plain", url=""):
        self.status_code = status_code
        self.text = text
        self.content = text.encode()
        self.headers = {"content-type": content_type}
        self.url = url


def test_docs_link_becomes_text_export_url():
    url = "https://docs.google.com/document/d/abc123/edit?usp=sharing"
    assert google_export_url(url) == (
        "https://docs.google.com/document/d/abc123/export?format=txt"
    )


def test_drive_file_link_becomes_download_url():
    url = "https://drive.google.com/file/d/xyz789/view?usp=sharing"
    assert google_export_url(url) == (
        "https://drive.google.com/uc?export=download&id=xyz789"
    )


def test_non_google_link_is_rejected():
    with pytest.raises(ValueError, match="does not look like a Google"):
        google_export_url("https://example.com/job")


def test_public_doc_text_is_returned():
    def fake_get(url, **kwargs):
        assert url.endswith("/export?format=txt")
        return FakeResponse(text="  Python Developer\nSkills: Python  ")

    text = fetch_google_doc_text(
        "https://docs.google.com/document/d/abc123/edit", get=fake_get
    )
    assert text == "Python Developer\nSkills: Python"


@pytest.mark.parametrize(
    "response",
    [
        FakeResponse(status_code=403), FakeResponse(status_code=404),
        FakeResponse(content_type="text/html", text="<html>Sign in</html>"),
        FakeResponse(url="https://accounts.google.com/signin"),
    ],
)
def test_private_link_error_is_clear(response):
    with pytest.raises(ValueError, match="Anyone with the link"):
        fetch_google_doc_text(
            "https://docs.google.com/document/d/abc123/edit",
            get=lambda url, **kwargs: response,
        )


def test_parse_job_private_link_returns_clear_400(monkeypatch):
    def fake_fetch(url):
        raise ValueError("This Google link is not public. Anyone with the link...")

    monkeypatch.setattr(main, "fetch_google_doc_text", fake_fetch)
    client = TestClient(main.app, raise_server_exceptions=False)
    response = client.post(
        "/parse-job", json={"url": "https://docs.google.com/document/d/abc123/edit"}
    )
    assert response.status_code == 400
    assert "Anyone with the link" in response.json()["detail"]


def test_parse_job_without_text_or_url_is_400():
    client = TestClient(main.app, raise_server_exceptions=False)
    response = client.post("/parse-job", json={})
    assert response.status_code == 400
    assert "Paste a job description" in response.json()["detail"]
