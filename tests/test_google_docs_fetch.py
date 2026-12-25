import google_docs


class FakeResponse:
    text = 'Job description text'
    status_code = 200
    url = 'https://docs.google.com/'
    headers = {'content-type': 'text/plain'}
    content = b'Job description text'

    def raise_for_status(self):
        return None


def test_fetch_uses_export_url(monkeypatch):
    seen = {}

    def fake_get(url, timeout=None, allow_redirects=True):
        seen['url'] = url
        return FakeResponse()

    monkeypatch.setattr(google_docs.requests, 'get', fake_get)
    text = google_docs.fetch_google_doc_text('https://docs.google.com/document/d/ABC123/edit', get=fake_get)
    assert text == 'Job description text'
    assert 'export?format=txt' in seen['url']
