import pytest

from google_docs import google_export_url


def test_non_google_link_is_rejected():
    with pytest.raises(ValueError):
        google_export_url('https://example.com/document')
