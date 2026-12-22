"""Streamlit frontend. Run: streamlit run app.py

Clean animated UI with a light/dark toggle. It talks to the FastAPI
backend (main.py); it never calls Groq or the database directly.
"""

import html
import json
import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="AI Job Placement Assistant", page_icon="💼", layout="wide")

# ---------- theme ----------
dark = st.sidebar.toggle("🌙 Dark mode", value=False)
theme = {
    "bg": "#0b1020" if dark else "#f6f8fc",
    "card": "#151c33" if dark else "#ffffff",
    "text": "#eef2ff" if dark else "#172033",
    "muted": "#aab6d3" if dark else "#5b6b82",
    "border": "#2a3557" if dark else "#dbe4f0",
}
CSS = """
<style>
@keyframes fadeUp {from {opacity:0; transform:translateY(14px)} to {opacity:1; transform:none}}
@keyframes shine {0% {background-position:0% 50%} 50% {background-position:100% 50%} 100% {background-position:0% 50%}}
@keyframes grow {from {width:0} to {width:var(--w)}}
.stApp {background:__BG__; color:__TEXT__; transition:background .35s ease, color .35s ease}
.block-container {max-width:1150px; padding-top:2rem; animation:fadeUp .55s ease both}
h1,h2,h3,p,label,.stMarkdown {color:__TEXT__ !important}
.hero {padding:2rem; border-radius:24px; color:white; margin-bottom:1.2rem;
  background:linear-gradient(120deg,#2563eb,#7c3aed,#0891b2); background-size:200% 200%;
  animation:shine 9s ease infinite, fadeUp .55s ease both; box-shadow:0 18px 40px rgba(37,99,235,.28)}
.hero h1 {color:white !important; margin:0; font-size:2.3rem; letter-spacing:-.03em}
.hero p {color:#e0e7ff !important; margin:.45rem 0 0; font-size:1.05rem}
.card {background:__CARD__; border:1px solid __BORDER__; border-radius:20px; padding:1.3rem;
  box-shadow:0 10px 30px rgba(15,23,42,.08); animation:fadeUp .55s ease both}
.muted {color:__MUTED__ !important}
.chip {display:inline-block; padding:.28rem .7rem; margin:.18rem; border-radius:999px; font-size:.88rem; font-weight:600}
.good {background:#dcfce7; color:#166534} .bad {background:#fee2e2; color:#991b1b} .pref {background:#dbeafe; color:#1e40af}
.bar {height:16px; background:__BORDER__; border-radius:999px; overflow:hidden}
.fill {height:100%; width:var(--w); border-radius:999px; background:linear-gradient(90deg,#22c55e,#2563eb); animation:grow 1s ease both}
div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input {
  background:__CARD__ !important; color:__TEXT__ !important; border:1px solid __BORDER__ !important; border-radius:14px !important}
.stButton button, .stDownloadButton button {background:__CARD__ !important; color:__TEXT__ !important;
  border:1px solid __BORDER__ !important; border-radius:999px; font-weight:700;
  transition:transform .18s ease, box-shadow .18s ease}
.stButton button p, .stDownloadButton button p {color:inherit !important}
.stButton button[kind="primary"], .stButton button[data-testid="baseButton-primary"] {
  background:linear-gradient(90deg,#2563eb,#7c3aed) !important; color:white !important; border:none !important}
.stButton button:hover, .stDownloadButton button:hover {transform:translateY(-2px); box-shadow:0 10px 22px rgba(37,99,235,.25)}
div[data-testid="stAlert"] {background:#dcfce7 !important; border-radius:14px}
div[data-testid="stAlert"] p {color:#14532d !important}
div[data-testid="stFileUploader"] section {background:__CARD__ !important; border:1px dashed __BORDER__ !important; border-radius:14px}
div[data-testid="stFileUploader"] span, div[data-testid="stFileUploader"] small {color:__MUTED__ !important}
section[data-testid="stSidebar"] {background:__CARD__; border-right:1px solid __BORDER__}
button[data-baseweb="tab"] {color:__TEXT__ !important; font-weight:700}
@media (prefers-reduced-motion: reduce) {* {animation:none !important; transition:none !important}}
</style>
"""
for key, value in theme.items():
    CSS = CSS.replace(f"__{key.upper()}__", value)
st.markdown(CSS, unsafe_allow_html=True)

# ---------- small helpers ----------
def api_post(path, **kwargs):
    response = requests.post(API + path, timeout=60, **kwargs)
    if not response.ok:
        detail = response.json().get("detail", response.text) if response.text else "Request failed"
        raise RuntimeError(detail)
    return response.json()


def split_skills(text):
    return [s.strip() for s in text.split(",") if s.strip()]


def chips(skills, css_class):
    if not skills:
        return '<span class="muted">None</span>'
    return "".join(f'<span class="chip {css_class}">{html.escape(s)}</span>' for s in skills)


defaults = {"job_text": "", "resume_text": "", "role": "", "required": "", "preferred": "",
            "candidate_name": "", "candidate_skills": "", "result": None}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

# ---------- sidebar ----------
st.sidebar.title("💼 Placement Assistant")
st.sidebar.caption("Groq parsing · FastAPI · SQLite")
try:
    healthy = requests.get(API + "/health", timeout=15).ok
    if healthy:
        st.sidebar.success("Backend connected")
    else:
        st.sidebar.error("Backend offline")
except requests.RequestException:
    st.sidebar.error("Backend offline — start: uvicorn main:app --reload")
if st.sidebar.button("✨ Load sample data", use_container_width=True):
    st.session_state.update({
        "job_text": "Python Developer at Acme. Required: Python, SQL, FastAPI. Preferred: Docker, Streamlit.",
        "resume_text": "Demo Candidate. Skills: Python, SQL, Streamlit. 2 years experience.",
        "role": "Python Developer", "required": "Python, SQL, FastAPI",
        "preferred": "Docker, Streamlit", "candidate_name": "Demo Candidate",
        "candidate_skills": "Python, SQL, Streamlit", "result": None})
    st.rerun()
st.sidebar.caption("Tip: sample data works without a Groq key. Parsing real text needs GROQ_API_KEY in the backend .env.")

st.markdown('<div class="hero"><h1>AI Job Placement Assistant</h1>'
            '<p>Paste a job, add a resume, and get a clear, explainable match score.</p></div>',
            unsafe_allow_html=True)

match_tab, history_tab, about_tab = st.tabs(["🎯 Match", "🗂️ History", "ℹ️ How it works"])

with match_tab:
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown('<div class="card"><h3>1 · Job description</h3></div>', unsafe_allow_html=True)
        st.text_area("Paste the job description", key="job_text", height=150)
        if st.button("Parse job with Groq", use_container_width=True):
            try:
                with st.spinner("Reading the job description…"):
                    job = api_post("/parse-job", json={"text": st.session_state.job_text})
                st.session_state.update({"role": job.get("role") or "",
                    "required": ", ".join(job.get("required_skills") or []),
                    "preferred": ", ".join(job.get("preferred_skills") or [])})
                st.success("Job parsed. You can edit the skills below.")
                st.rerun()
            except Exception as error:
                st.error(str(error))
        st.text_input("Role", key="role")
        st.text_input("Required skills (comma separated)", key="required")
        st.text_input("Preferred skills (comma separated)", key="preferred")
    with right:
        st.markdown('<div class="card"><h3>2 · Candidate resume</h3></div>', unsafe_allow_html=True)
        uploaded = st.file_uploader("Upload PDF, DOCX or TXT", type=["pdf", "docx", "txt"])
        st.text_area("…or paste resume text", key="resume_text", height=105)
        if st.button("Parse resume with Groq", use_container_width=True):
            try:
                with st.spinner("Reading the resume…"):
                    if uploaded:
                        candidate = api_post("/parse-resume", files={"file": (uploaded.name, uploaded.getvalue())})
                    else:
                        candidate = api_post("/parse-resume", data={"text": st.session_state.resume_text})
                st.session_state.update({"candidate_name": candidate.get("name") or "",
                    "candidate_skills": ", ".join(candidate.get("skills") or [])})
                st.success("Resume parsed. You can edit the skills below.")
                st.rerun()
            except Exception as error:
                st.error(str(error))
        st.text_input("Candidate name", key="candidate_name")
        st.text_input("Candidate skills (comma separated)", key="candidate_skills")

    st.write("")
    if st.button("🎯 Calculate match score", type="primary", use_container_width=True):
        payload = {"job": {"role": st.session_state.role or "Unknown role",
                           "required_skills": split_skills(st.session_state.required),
                           "preferred_skills": split_skills(st.session_state.preferred)},
                   "candidate": {"name": st.session_state.candidate_name or "Unknown candidate",
                                 "skills": split_skills(st.session_state.candidate_skills)}}
        try:
            with st.spinner("Scoring and saving to SQLite…"):
                st.session_state.result = api_post("/match", json=payload)
        except Exception as error:
            st.error(str(error))

    result = st.session_state.result
    if result:
        score = float(result["score"])
        st.markdown(f"""<div class="card"><h2>{score:.1f}% · {html.escape(result['fit'])}</h2>
        <p class="muted">{html.escape(result['candidate_name'])} for {html.escape(result['role'])} — saved to history.</p>
        <div class="bar"><div class="fill" style="--w:{score}%"></div></div>
        <h4>Matched required skills</h4>{chips(result['matched_skills'], 'good')}
        <h4>Missing required skills</h4>{chips(result['missing_skills'], 'bad')}
        <h4>Matched preferred skills</h4>{chips(result.get('matched_preferred_skills', []), 'pref')}</div>""",
                    unsafe_allow_html=True)
        st.download_button("⬇️ Download result JSON", json.dumps(result, indent=2),
                           "match-result.json", "application/json")

with history_tab:
    st.subheader("Saved matches (SQLite)")
    if st.button("🔄 Refresh history"):
        st.rerun()
    try:
        rows = requests.get(API + "/matches", timeout=30).json()
        if rows:
            st.dataframe([{k: row[k] for k in ("candidate_name", "role", "score", "fit", "created_at")} for row in rows],
                         use_container_width=True, hide_index=True)
        else:
            st.info("No matches yet. Calculate your first match in the Match tab.")
    except Exception as error:
        st.error(f"Could not load history: {error}")

with about_tab:
    st.markdown("""### How it works
1. **Streamlit** (this page) collects the job and resume.
2. **FastAPI** (`main.py`) receives the request.
3. **Groq + Pydantic** turn free text into clean job/candidate data.
4. **Scoring** is simple: 90% required skills + 10% preferred skills.
5. **SQLite** via SQLModel saves every result for the History tab.
""")
