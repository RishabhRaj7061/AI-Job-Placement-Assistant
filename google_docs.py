"""Fetch plain text from a public Google Docs / Drive link.

Only links shared as "Anyone with the link" can be read without signing
in. A private link gets a clear error telling the user how to fix it.
"""

import re
from urllib.parse import parse_qs, urlparse

import requests

from job_parser import extract_text

PRIVATE_LINK_ERROR = (
    "This Google link could not be opened - it may be private or deleted. "
    "In Google Drive, set sharing to 'Anyone with the link' (Viewer), "
    "then try again - or paste the job description text instead."
)
INVALID_LINK_ERROR = (
    "That does not look like a Google Docs or Drive link. "
    "Paste a docs.google.com or drive.google.com link, "
    "or paste the job description text instead."
)


def google_export_url(url: str) -> str:
    """Turn a Docs/Drive share link into a plain-text download URL."""
    parsed = urlparse(url.strip())
    if parsed.hostname not in ("docs.google.com", "drive.google.com"):
        raise ValueError(INVALID_LINK_ERROR)
    match = re.search(r"/(?:document|file)/d/([\w-]+)", parsed.path)
    file_id = match.group(1) if match else parse_qs(parsed.query).get("id", [""])[0]
    if not file_id:
        raise ValueError(INVALID_LINK_ERROR)
    if parsed.hostname == "docs.google.com" or "/document/" in parsed.path:
        return f"https://docs.google.com/document/d/{file_id}/export?format=txt"
    return f"https://drive.google.com/uc?export=download&id={file_id}"


def fetch_google_doc_text(url: str, get=requests.get) -> str:
    """Download the text behind a public Google Docs / Drive link."""
    try:
        response = get(google_export_url(url), timeout=30, allow_redirects=True)
    except requests.RequestException as error:
        raise ValueError(f"Could not reach Google to read that link: {error}") from error
    # A private file bounces to a sign-in / request-access page.
    if response.status_code in (401, 403, 404) or "accounts.google.com" in response.url:
        raise ValueError(PRIVATE_LINK_ERROR)
    if response.status_code != 200:
        raise ValueError(
            f"Google returned HTTP {response.status_code} for that link. "
            "Check the link is correct and shared as 'Anyone with the link'."
        )
    content_type = response.headers.get("content-type", "").lower()
    if "text/html" in content_type:  # sign-in page, not document text
        raise ValueError(PRIVATE_LINK_ERROR)
    if "pdf" in content_type:
        text = extract_text("job.pdf", response.content)
    elif "wordprocessingml" in content_type:
        text = extract_text("job.docx", response.content)
    else:
        text = response.text
    if not text.strip():
        raise ValueError("No readable text was found in that Google document.")
    return text.strip()

_orig_fetch = fetch_google_doc_text

def fetch_google_doc_text(url: str, get=requests.get) -> str:
    response = get(google_export_url(url), timeout=30, allow_redirects=True)
    print('drive fetch', response.status_code, response.headers.get('content-type'), response.content[:4], flush=True)
    if response.content[:4] == b'%PDF':
        text = extract_text('job.pdf', response.content)
        if text.strip():
            return text.strip()
    return _orig_fetch(url, get=get)
