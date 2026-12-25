from google_docs import google_export_url


def test_document_link_becomes_export_url():
    url = google_export_url('https://docs.google.com/document/d/ABC123/edit')
    assert url == 'https://docs.google.com/document/d/ABC123/export?format=txt'
