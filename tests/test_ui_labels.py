"""UI label tests: single Parse, Clean data below it, dark default."""

from pathlib import Path


def test_ui_labels():
    root = Path(__file__).resolve().parents[1]
    source = (root / "app.py").read_text()
    config = (root / ".streamlit" / "config.toml").read_text()
    # One Parse button parses both the job and the resume together.
    assert source.count('st.button("Parse"') == 1
    assert '"/parse-job"' in source
    assert '"/parse-resume"' in source
    # Clean data sits below Parse.
    assert source.index('st.button("Parse"') < source.index('key="clean_data"')
    # Dark is the default theme, in the app state and the base theme.
    assert 'st.session_state.setdefault("dark_mode", True)' in source
    assert 'base = "dark"' in config
    assert 'button("Light"' in source
    assert 'button("Dark"' in source
    assert "Google Docs / Drive link" in source
