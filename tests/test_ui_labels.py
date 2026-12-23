"""UI label tests: exact Parse buttons, light/dark, Google link field."""

from pathlib import Path


def test_ui_labels():
    source = (Path(__file__).resolve().parents[1] / "app.py").read_text()
    # Both the job and resume buttons are labelled exactly "Parse".
    assert source.count('st.button("Parse"') == 2
    assert 'button("Light"' in source
    assert 'button("Dark"' in source
    assert "Google Docs / Drive link" in source
