"""Streamlit frontend. Run: streamlit run app.py

Simple, clean UI with Light/Dark buttons. It talks to the FastAPI
backend (main.py); it never calls Groq or the database directly.
"""

import html
import json
# 1. Setup: imports and backend address
import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="AI Job Placement Assistant", layout="wide")

# ---------- theme (light / dark) ----------
# Theme lives in session_state and is set by button callbacks, so clicking
# Light/Dark always applies on the very next rerun.
st.session_state.setdefault("dark_mode", False)


def set_dark_mode(value):
    st.session_state.dark_mode = value


def clean_data(state):
    # Clean data button: empty every input, parsed result and match.
    # Theme and saved history stay, so the user can start a fresh match.
    for key in ("job_text", "job_url", "resume_text"):
        state[key] = ""
    for key in ("job", "candidate", "result"):
        state[key] = None
    # A new uploader key gives a fresh, empty upload box (Streamlit rule).
    state["resume_upload_id"] = state.get("resume_upload_id", 0) + 1


# 2. Theme colors + CSS. This only changes looks, not features.
dark = bool(st.session_state.dark_mode)
theme = {
    "bg": "#0d1117" if dark else "#f4f2ee",
    "card": "#161b22" if dark else "#ffffff",
    "sidebar": "#161b22" if dark else "#ffffff",
    "text": "#e6edf3" if dark else "#191919",
    "muted": "#9fb0c3" if dark else "#444444",
    "accent": "#1f6feb" if dark else "#0a66c2",
    "border": "#30363d" if dark else "#d9d9d9",
    "input_bg": "#0d1117" if dark else "#ffffff",
    "chip_bg": "#1c2b3a" if dark else "#e8f3ff",
    "chip_text": "#a5d6ff" if dark else "#0a4d8c",
    "shadow": "rgba(0,0,0,.35)" if dark else "rgba(0,0,0,.08)",
}

st.markdown(
    f"""
    <style>
    :root {{
        --app-bg: {theme['bg']}; --app-card: {theme['card']};
        --app-sidebar: {theme['sidebar']}; --app-text: {theme['text']};
        --app-muted: {theme['muted']}; --app-accent: {theme['accent']};
        --app-border: {theme['border']}; --app-input-bg: {theme['input_bg']};
        --app-chip-bg: {theme['chip_bg']}; --app-chip-text: {theme['chip_text']};
        --app-shadow: {theme['shadow']};
    }}
    .stApp {{ background: var(--app-bg); color: var(--app-text); }} [data-testid="stHeader"] {{ background: var(--app-bg); }} textarea::placeholder, input::placeholder {{ color: var(--app-muted) !important; opacity: 1; }}
    [data-testid="stSidebar"] {{
        background: var(--app-sidebar); color: var(--app-text);
        border-right: 1px solid var(--app-border);
    }}
    .hero, .card {{
        background: var(--app-card); color: var(--app-text);
        border: 1px solid var(--app-border); border-radius: 12px;
        padding: 20px 24px; margin-bottom: 16px;
        box-shadow: 0 2px 8px var(--app-shadow);
    }}
    .hero h1 {{ margin: 0 0 6px; font-size: 28px; }}
    .hero p, .card p {{ margin: 0; color: var(--app-muted); }}
    .stMarkdown, label, [data-testid="stWidgetLabel"] p {{
        color: var(--app-text) !important;
    }}
    [data-testid="stTextArea"] textarea,
    [data-testid="stTextInput"] input {{
        background: var(--app-input-bg) !important;
        color: var(--app-text) !important;
        border: 1px solid var(--app-border) !important;
        border-radius: 8px !important;
    }}
    [data-testid="stFileUploaderDropzone"] {{
        background: var(--app-input-bg); color: var(--app-text);
        border: 1px dashed var(--app-border); border-radius: 8px;
    }}
    .stButton > button, .stDownloadButton > button {{
        background: var(--app-accent); color: #ffffff;
        border: none; border-radius: 999px; font-weight: 600;
        padding: 8px 22px;
    }}
    .stButton > button:hover {{ filter: brightness(1.1); color: #ffffff; }}
    [data-testid="stTabs"] [role="tab"] {{
        color: var(--app-muted); font-weight: 600;
    }}
    [data-testid="stTabs"] [aria-selected="true"] {{ color: var(--app-accent); }}
    [data-testid="stDataFrame"] {{
        background: var(--app-card); color: var(--app-text);
        border: 1px solid var(--app-border); border-radius: 8px;
    }}
    .chip {{
        display: inline-block; background: var(--app-chip-bg);
        color: var(--app-chip-text); border-radius: 999px;
        padding: 3px 12px; margin: 3px 4px 3px 0; font-size: 13px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# 3. State + small helpers (backend calls, skill chips)
# Remember values between clicks. Streamlit reruns this file on every click,
# so session_state is where the inputs and results live.
DEFAULTS = {"job_text": "", "job_url": "", "resume_text": "", "job": None,
            "candidate": None, "result": None, "history": [],
            "dark_mode": False, "resume_upload_id": 0}
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


# Send data to backend; return its JSON, or raise a readable error.
def api_post(path, **kwargs):
    response = requests.post(f"{API}{path}", timeout=120, **kwargs)
    if response.ok:
        return response.json()
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    raise RuntimeError(detail)


# Read data from backend (used for health check and history).
def api_get(path):
    response = requests.get(f"{API}{path}", timeout=30)
    response.raise_for_status()
    return response.json()


# Show a list of skills as small rounded labels.
def chips(title, items):
    if items:
        st.markdown(f"**{title}**")
        st.markdown(
            "".join(f'<span class="chip">{html.escape(str(i))}</span>' for i in items),
            unsafe_allow_html=True,
        )


# 4. Sidebar: theme switch + backend status (same UI as before)
with st.sidebar:
    st.markdown("### Theme")
    light_col, dark_col = st.columns(2)
    light_col.button("Light", on_click=set_dark_mode, args=(False,))
    dark_col.button("Dark", on_click=set_dark_mode, args=(True,))
    st.caption("Dark mode is on." if dark else "Light mode is on.")
    st.divider()
    st.markdown("### Backend")
    st.caption(API)
    try:
        api_get("/health")
        st.success("Backend is online.")
    except Exception:
        st.error("Backend is offline. Start it, then refresh.")

# ---------- header ----------
st.markdown(
    '<div class="hero"><h1>AI Job Placement Assistant</h1>'
    "<p>Paste a job description or a Google Docs link, add a resume, "
    "and get a match score.</p></div>",
    unsafe_allow_html=True,
)

# Clean data button: on_click runs clean_data before the page redraws.
st.button("Clean data", key="clean_data", on_click=clean_data, args=(st.session_state,))

match_tab, history_tab, help_tab = st.tabs(["Match", "History", "How it works"])

# Match tab holds steps 5-6 below.
with match_tab:
    # 5. Two columns: job on the left, resume on the right (same UI)
    job_col, resume_col = st.columns(2)

    with job_col:
        st.markdown("#### 1. Job description")
        job_text = st.text_area(
            "Paste the job description",
            height=180,
            placeholder="Python Developer at Acme. Skills: Python, SQL...",
            key="job_text",
        )
        job_url = st.text_input(
            "Or paste a Google Docs / Drive link",
            placeholder="https://docs.google.com/document/d/...",
            key="job_url",
            help="The link must be shared as 'Anyone with the link' (Viewer).",
        )
        if st.button("Parse", key="parse_job"):
            try:
                with st.spinner("Reading the job..."):
                    st.session_state.job = api_post(
                        "/parse-job", json={"text": job_text, "url": job_url}
                    )
                st.session_state.result = None
                st.success("Job parsed.")
            except Exception as error:
                st.error(str(error))
        job = st.session_state.job
        if job:
            st.markdown(
                f"**{job.get('role') or 'Job'}**"
                + (f" at {job['company_name']}" if job.get("company_name") else "")
            )
            if job.get("location"):
                st.caption(job["location"])
            chips("Required skills", job.get("required_skills", []))
            chips("Preferred skills", job.get("preferred_skills", []))

    with resume_col:
        st.markdown("#### 2. Resume")
        resume_file = st.file_uploader(
            "Upload a resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"],
            key=f"resume_file_{st.session_state.get('resume_upload_id', 0)}",
        )
        resume_text = st.text_area(
            "Or paste the resume text",
            height=120,
            placeholder="Jane Doe. Skills: Python, SQL...",
            key="resume_text",
        )
        if st.button("Parse", key="parse_resume"):
            try:
                with st.spinner("Reading the resume..."):
                    if resume_file is not None:
                        st.session_state.candidate = api_post(
                            "/parse-resume",
                            files={"file": (resume_file.name, resume_file.getvalue())},
                        )
                    else:
                        st.session_state.candidate = api_post(
                            "/parse-resume", data={"text": resume_text}
                        )
                st.session_state.result = None
                st.success("Resume parsed.")
            except Exception as error:
                st.error(str(error))
        candidate = st.session_state.candidate
        if candidate:
            st.markdown(f"**{candidate.get('name') or 'Candidate'}**")
            if candidate.get("email"):
                st.caption(candidate["email"])
            chips("Skills", candidate.get("skills", []))

    st.divider()
    st.markdown("#### 3. Match score")
    if st.button("Calculate match score"):
        if not st.session_state.job or not st.session_state.candidate:
            st.warning("Parse a job and a resume first.")
        else:
            try:
                with st.spinner("Scoring..."):
                    st.session_state.result = api_post(
                        "/match",
                        json={
                            "job": st.session_state.job,
                            "candidate": st.session_state.candidate,
                        },
                    )
            except Exception as error:
                st.error(str(error))
    result = st.session_state.result
    if result:
        st.metric("Match score", f"{result['score']}%")
        st.progress(min(max(result["score"], 0), 100) / 100)
        chips("Matched skills", result.get("matched_skills", []))
        chips("Missing skills", result.get("missing_skills", []))
        if result.get("fit"):
            st.write(result["fit"])
        st.download_button(
            "Download result (JSON)",
            data=json.dumps(result, indent=2),
            file_name="match-result.json",
            mime="application/json",
        )

# 6. History tab: past matches saved by backend
with history_tab:
    if st.button("Refresh history"):
        try:
            st.session_state.history = api_get("/matches")
        except Exception as error:
            st.error(str(error))
    if st.session_state.history:
        st.dataframe(st.session_state.history, use_container_width=True)
    else:
        st.caption("No saved matches yet. Calculate a score, then refresh.")

# 7. How it works tab: simple steps for the user
with help_tab:
    st.markdown(
        """
        1. **Job** - paste the job description, or paste a Google Docs /
           Drive link shared as *Anyone with the link* (Viewer), then
           click **Parse**.
        2. **Resume** - upload a PDF/DOCX/TXT file or paste the text,
           then click **Parse**.
        3. **Score** - click **Calculate match score**. The result is
           saved and appears under **History**.

        Use **Light** / **Dark** in the sidebar to switch theme.
        """
    )
