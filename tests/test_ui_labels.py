"""UI label tests: single Parse, Clean data below it, dark default."""

from pathlib import Path


def _read(name):
    root = Path(__file__).resolve().parents[1]
    return (root / name).read_text()


def test_ui_labels():
    source = _read("app.py") + _read("auth.py")
    config = _read(".streamlit/config.toml")
    # One Parse button parses both the job and the resume together.
    assert source.count('st.button("Parse"') == 1
    assert '/parse-job"' in source
    assert '/parse-resume"' in source
    # Clean data sits below Parse.
    assert source.index('st.button("Parse"') < source.index('key="clean_data"')
    # Light is the default theme, in the app state and the base theme.
    assert 'st.session_state.setdefault("dark_mode", False)' in source
    assert 'base = "light"' in config
    assert '☀️ Light' in source
    assert '🌙 Dark' in source
    assert "Google Docs / Drive link" in source
    assert "st.sidebar" not in source
    assert "Backend status" not in source
    assert "Paste resume" not in source
    assert "Your details" not in source
    assert "assets/user-searching.svg" in source
    assert 'user-searching-tojCzHtuR7' in source
    assert 'Continue as Guest' in source
    assert 'Sign in' in source
    assert 'Relevant jobs for your skills' in source


def test_restyle():
    source = _read("app.py")
    config = _read(".streamlit/config.toml")
    # Black/white/mint palette, pill buttons, pastel cards, animation.
    assert "#4fe3c1" in source and "#63f2b6" in config
    assert "border-radius:999px" in source
    assert "PASTELS" in source
    assert "@keyframes fadeUp" in source
    assert "prefers-reduced-motion" in source
    # Bold mixed headline with a serif-italic accent word.
    assert "<em>right role</em>" in source
    # Black slider shows honest latest checked roles, not job listings,
    # and never exposes candidate names.
    assert "LATEST CHECKED ROLES" in source
    assert "not live job listings" in source
    assert "get_matches" in source
