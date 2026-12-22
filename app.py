"""Streamlit frontend. Run: streamlit run app.py

Clean UI with Light/Dark theme buttons: LinkedIn-style light mode and
GitHub-style dark mode. It talks to the FastAPI backend (main.py);
it never calls Groq or the database directly.
"""
import html
import json
import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="AI Job Placement Assistant", page_icon="💼", layout="wide")

# ---------- theme ----------
# Light = LinkedIn: warm grey feed (#f4f2ee), white cards, blue #0a66c2,
# near-black text #191919. Dark = GitHub: #0d1117 canvas, #161b22 cards,
# #e6edf3 text, blue links #58a6ff. Every text/background pair below is
# picked for readable contrast in BOTH modes (muted text included).
# Theme lives in session_state and is set by button callbacks, so clicking
# Light/Dark always applies on the very next rerun (no toggle widget state
# to get out of sync).
st.session_state.setdefault("dark_mode", False)


def set_dark_mode(value):
    st.session_state.dark_mode = value


dark = bool(st.session_state.dark_mode)
theme = {
    "bg": "#0d1117" if dark else "#f4f2ee",
    "card": "#161b22" if dark else "#ffffff",
    "sidebar": "#161b22" if dark else "#ffffff",
    "text": "#e6edf3" if dark else "#191919",
    "muted": "#9ea7b3" if dark else "#595959",
    "border": "#30363d" if dark else "#d9d9d9",
    "primary": "#1f6feb" if dark else "#0a66c2",
    "primary_hover": "#388bfd" if dark else "#004182",
    "link": "#58a6ff" if dark else "#0a66c2",
    "input": "#0d1117" if dark else "#ffffff",
    "btn_bg": "#21262d" if dark else "#ffffff",
    "btn_text": "#e6edf3" if dark else "#0a66c2",
    "btn_border": "#3d444d" if dark else "#0a66c2",
    "btn_hover": "#30363d" if dark else "#e8f3ff",
    "shadow": "rgba(0,0,0,.5)" if dark else "rgba(0,0,0,.12)",
    "hero1": "#1f6feb" if dark else "#0a66c2",
    "hero2": "#0d419d" if dark else "#004182",
    "good_bg": "#12261e" if dark else "#e6f4ea",
    "good_text": "#3fb950" if dark else "#116329",
    "bad_bg": "#2d1416" if dark else "#ffebe9",
    "bad_text": "#ff7b72" if dark else "#a40e26",
    "pref_bg": "#0c2d6b" if dark else "#e8f3ff",
    "pref_text": "#79b8ff" if dark else "#004182",
}
CSS = """
<style>
@keyframes fadeUp {from {opacity:0; transform:translateY(10px)} to {opacity:1; transform:none}}
@keyframes grow {from {width:0} to {width:var(--w)}}
/* LinkedIn/GitHub system font stack: native, clean, no webfont download */
.stApp, .stApp button, .stApp input, .stApp textarea, .stApp select {
  font-family:-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans",
  Helvetica, Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji";
}
.stApp {background:__BG__; color:__TEXT__; font-size:16px;
  transition:background .3s ease, color .3s ease}
header[data-testid="stHeader"] {background:transparent}
[data-testid="stToolbar"] button, [data-testid="stSidebarCollapsedControl"] {color:__TEXT__}
/* Tight layout: small page padding and element gaps so the Job and
   Resume sections sit close together instead of floating apart. */
.block-container {max-width:1180px; padding-top:1.1rem; padding-bottom:1.5rem;
  animation:fadeUp .45s ease both}
div[data-testid="stVerticalBlock"] {gap:.55rem}
div[data-testid="stHorizontalBlock"] {gap:1rem}
div[data-testid="stElementContainer"] {margin-bottom:0}
h1,h2,h3,h4 {color:__TEXT__ !important; font-weight:600; letter-spacing:-.01em;
  margin:0; padding:0; line-height:1.25}
p, li, label, .stMarkdown {color:__TEXT__}
[data-testid="stMarkdownContainer"] p {margin:0}
a {color:__LINK__}
::selection {background:__PRIMARY__; color:#ffffff}
:focus-visible {outline:2px solid __PRIMARY__; outline-offset:2px}
section[data-testid="stSidebar"] {background:__SIDEBAR__; border-right:1px solid __BORDER__}
section[data-testid="stSidebar"] h1 {font-size:1.3rem; margin:.4rem 0 .15rem}
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label {color:__TEXT__}
.hero {padding:1.15rem 1.5rem; border-radius:12px; color:#ffffff; margin-bottom:.7rem;
  background:linear-gradient(120deg, __HERO1__, __HERO2__);
  border:1px solid __BORDER__; box-shadow:0 1px 3px __SHADOW__}
.hero h1 {color:#ffffff !important; margin:0 0 .25rem; font-size:1.7rem; font-weight:700}
.hero p {color:#ffffff; opacity:.94; margin:0; font-size:.98rem}
.card {background:__CARD__; border:1px solid __BORDER__; border-radius:8px;
  padding:.6rem .9rem; margin-bottom:.15rem; box-shadow:0 1px 2px __SHADOW__}
.card h2, .card h3, .card h4 {margin:0; font-size:1.08rem; line-height:1.25;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.muted {color:__MUTED__}
[data-testid="stWidgetLabel"] {margin-bottom:.15rem}
[data-testid="stWidgetLabel"] p {color:__TEXT__; font-weight:600; font-size:.88rem; margin:0}
[data-testid="stCaptionContainer"] {opacity:1}
[data-testid="stCaptionContainer"] p, .stCaption {color:__MUTED__ !important; margin:0}
.stTextArea textarea, .stTextInput input, .stSelectbox select {
  background:__INPUT__ !important; color:__TEXT__ !important;
  border:1px solid __BORDER__ !important; border-radius:6px !important;
  padding:.45rem .6rem !important}
.stTextArea textarea:focus, .stTextInput input:focus {
  border-color:__PRIMARY__ !important; outline:1px solid __PRIMARY__ !important;
  box-shadow:none !important}
.stTextArea textarea::placeholder, .stTextInput input::placeholder {
  color:__MUTED__ !important; opacity:1}
.stButton > button, .stDownloadButton > button, [data-testid="stFileUploader"] button {
  background:__BTN_BG__; color:__BTN_TEXT__; border:1px solid __BTN_BORDER__;
  border-radius:999px; font-weight:600; padding:.35rem 1rem; min-height:0;
  transition:background .15s ease, border-color .15s ease}
.stButton > button p, .stDownloadButton > button p,
[data-testid="stFileUploader"] button p {color:inherit !important; margin:0}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stFileUploader"] button:hover {
  background:__BTN_HOVER__; color:__BTN_TEXT__; border-color:__PRIMARY__}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  background:__PRIMARY__ !important; color:#ffffff !important;
  border:1px solid __PRIMARY__ !important}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  background:__PRIMARY_HOVER__ !important; border-color:__PRIMARY_HOVER__ !important}
[data-testid="stFileUploader"] section {
  background:__INPUT__; border:1px dashed __BORDER__; border-radius:8px;
  color:__MUTED__; padding:.55rem .75rem}
[data-testid="stFileUploader"] small, [data-testid="stFileUploader"] span {color:__MUTED__}
button[data-baseweb="tab"] {color:__MUTED__; font-weight:600; padding:.35rem .6rem}
button[data-baseweb="tab"] p {color:inherit; margin:0}
button[data-baseweb="tab"][aria-selected="true"] {color:__LINK__}
[data-baseweb="tab-highlight"] {background:__PRIMARY__}
[data-baseweb="tab-border"] {background:__BORDER__}
div[data-testid="stAlert"] {border-radius:8px; border:1px solid __BORDER__;
  background:__CARD__; color:__TEXT__; padding:.55rem .8rem}
div[data-testid="stAlert"] > div {background:transparent !important; color:inherit}
div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
  background:__GOOD_BG__; color:__GOOD_TEXT__}
div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
  background:__BAD_BG__; color:__BAD_TEXT__}
div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
  background:__PREF_BG__; color:__PREF_TEXT__}
div[data-testid="stAlert"] p {color:inherit !important; margin:0}
div[data-testid="stAlert"] svg {color:inherit}
.chip {display:inline-block; padding:.2rem .65rem; margin:.12rem; border-radius:999px;
  font-size:.85rem; font-weight:600}
.good {background:__GOOD_BG__; color:__GOOD_TEXT__}
.bad {background:__BAD_BG__; color:__BAD_TEXT__}
.pref {background:__PREF_BG__; color:__PREF_TEXT__}
[data-testid="stMetric"] {background:__CARD__; border:1px solid __BORDER__;
  border-radius:8px; padding:.6rem .8rem}
[data-testid="stMetricLabel"] p {color:__MUTED__; margin:0}
[data-testid="stMetricValue"] {color:__TEXT__; font-weight:700}
[data-testid="stDataFrame"] {border:1px solid __BORDER__; border-radius:8px}
[data-testid="stExpander"] {background:__CARD__; border:1px solid __BORDER__; border-radius:8px}
.bar {height:14px; background:__BORDER__; border-radius:999px; overflow:hidden; margin:.35rem 0 .6rem}
.fill {height:100%; width:var(--w); border-radius:999px;
  background:linear-gradient(90deg, __PRIMARY__, __LINK__); animation:grow .9s ease both}
hr {border-color:__BORDER__; margin:.5rem 0}
@media (max-width:700px) {.hero {padding:1rem} .hero h1 {font-size:1.4rem}}
@media (prefers-reduced-motion: reduce) {
  .block-container, .fill {animation:none}
}
</style>
"""
for _key, _value in theme.items():
    CSS = CSS.replace("__" + _key.upper() + "__", _value)
st.markdown(CSS, unsafe_allow_html=True)


def api_post(path, **kwargs):
    response = requests.post(f"{API}{path}", timeout=60, **kwargs)
    if not response.ok:
        detail = response.json().get("detail", response.text)
        raise RuntimeError(detail or f"Request failed ({response.status_code})")
    return response.json()


# Cached so theme-button reruns stay instant: without this, every click
# blocked on the health/history HTTP calls and felt like a dead button.
@st.cache_data(ttl=60, show_spinner=False)
def backend_healthy():
    try:
        return requests.get(f"{API}/health", timeout=15).ok
    except Exception:
        return False


@st.cache_data(ttl=15, show_spinner=False)
def fetch_history():
    try:
        return requests.get(f"{API}/matches", timeout=30).json(), None
    except Exception as exc:
        return None, str(exc)


def chips(items, cls):
    if not items:
        return "<span class='muted'>None</span>"
    return " ".join(
        f"<span class='chip {cls}'>{html.escape(str(item))}</span>" for item in items
    )


def split_skills(text):
    return [skill.strip() for skill in text.split(",") if skill.strip()]


defaults = {
    "job_text": "", "resume_text": "", "role": "", "required": "", "preferred": "",
    "candidate_name": "", "candidate_skills": "", "result": None,
}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

with st.sidebar:
    st.markdown("**Theme**")
    theme_light, theme_dark = st.columns(2)
    theme_light.button("☀️ Light", key="theme_light",
                       type="primary" if not dark else "secondary",
                       use_container_width=True,
                       on_click=set_dark_mode, args=(False,))
    theme_dark.button("🌙 Dark", key="theme_dark",
                      type="primary" if dark else "secondary",
                      use_container_width=True,
                      on_click=set_dark_mode, args=(True,))
    st.title("💼 Placement Assistant")
    st.caption("Groq parsing · FastAPI · SQLite")
    if backend_healthy():
        st.success("Backend connected")
    else:
        st.error("Backend offline — start it first")

st.markdown(
    "<div class='hero'><h1>AI Job Placement Assistant</h1>"
    "<p>Paste a job, add a resume, and get a clear, explainable match score.</p></div>",
    unsafe_allow_html=True,
)

tab_match, tab_history, tab_about = st.tabs(["🎯 Match", "🗂️ History", "ℹ️ How it works"])

with tab_match:
    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown("<div class='card'><h3>1 · Job description</h3></div>",
                    unsafe_allow_html=True)
        st.text_area("Paste the job description", key="job_text", height=118)
        if st.button("Parse job with Groq", use_container_width=True):
            try:
                with st.spinner("Groq is reading the job…"):
                    data = api_post("/parse-job",
                                    json={"text": st.session_state.job_text})
                st.session_state.role = data.get("role") or ""
                st.session_state.required = ", ".join(data.get("required_skills", []))
                st.session_state.preferred = ", ".join(data.get("preferred_skills", []))
                st.success("Job parsed. Review the skills before matching.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        st.text_input("Role", key="role")
        st.text_input("Required skills (comma separated)", key="required")
        st.text_input("Preferred skills (comma separated)", key="preferred")

    with right:
        st.markdown("<div class='card'><h3>2 · Candidate resume</h3></div>",
                    unsafe_allow_html=True)
        uploaded = st.file_uploader("Upload PDF, DOCX or TXT",
                                    type=["pdf", "docx", "txt"])
        st.text_area("…or paste resume text", key="resume_text", height=84)
        if st.button("Parse resume with Groq", use_container_width=True):
            try:
                with st.spinner("Groq is reading the resume…"):
                    if uploaded:
                        data = api_post("/parse-resume", files={
                            "file": (uploaded.name, uploaded.getvalue())})
                    else:
                        data = api_post("/parse-resume",
                                        data={"text": st.session_state.resume_text})
                st.session_state.candidate_name = data.get("name") or ""
                st.session_state.candidate_skills = ", ".join(data.get("skills", []))
                st.success("Resume parsed. Review the skills before matching.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        st.text_input("Candidate name", key="candidate_name")
        st.text_input("Candidate skills (comma separated)", key="candidate_skills")

    if st.button("🎯 Calculate match score", type="primary", use_container_width=True):
        payload = {
            "job": {"role": st.session_state.role or "Unknown role",
                    "required_skills": split_skills(st.session_state.required),
                    "preferred_skills": split_skills(st.session_state.preferred)},
            "candidate": {"name": st.session_state.candidate_name or "Unknown candidate",
                          "skills": split_skills(st.session_state.candidate_skills)},
        }
        try:
            st.session_state.result = api_post("/match", json=payload)
            fetch_history.clear()
        except Exception as exc:
            st.error(str(exc))

    result = st.session_state.result
    if result:
        score = float(result["score"])
        st.markdown(
            f"<div class='card'><h2>{score:.1f}% — {html.escape(result['fit'])}</h2>"
            f"<p class='muted'>{html.escape(result.get('candidate_name') or 'Candidate')} · "
            f"{html.escape(result.get('role') or 'Role')}</p>"
            f"<div class='bar'><div class='fill' style='--w:{score}%'></div></div>"
            f"<h4>Matched required skills</h4>{chips(result['matched_skills'], 'good')}"
            f"<h4>Missing required skills</h4>{chips(result['missing_skills'], 'bad')}"
            f"<h4>Matched preferred skills</h4>"
            f"{chips(result.get('matched_preferred_skills', []), 'pref')}</div>",
            unsafe_allow_html=True,
        )
        st.download_button("⬇️ Download result JSON", json.dumps(result, indent=2),
                           "match-result.json", "application/json")

with tab_history:
    st.subheader("Saved matches")
    if st.button("🔄 Refresh history"):
        fetch_history.clear()
        st.rerun()
    rows, history_error = fetch_history()
    if history_error:
        st.error(f"Could not load history: {history_error}")
    elif rows:
        st.dataframe(
            [{"candidate": r["candidate_name"], "role": r["role"],
              "score": r["score"], "fit": r["fit"],
              "created_at": r["created_at"]} for r in rows],
            use_container_width=True, hide_index=True,
        )
    else:
        st.info("No matches saved yet.")

with tab_about:
    st.markdown("""
### How it works
1. Paste a job description and a resume (or upload a PDF, DOCX or TXT resume).
2. Optionally parse with Groq, then review/edit skills.
3. Calculate match — required skills are worth 90%, preferred 10%.
4. Results save to SQLite and appear in **History**.
""")
