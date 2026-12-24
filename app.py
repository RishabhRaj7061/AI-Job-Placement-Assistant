"""Streamlit frontend. Run: streamlit run app.py

Jobright-inspired look (original branding/copy): white/black/mint, pill
buttons, pastel cards. Light is the default; Light/Dark both work. Talks to
the FastAPI backend only; never calls Groq or the database directly.
"""
import html
import json
import os

import requests
import streamlit as st
from auth import render_auth
from parsed_card import render_parsed, render_match
from soft_skills import is_soft_skill

API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="AI Job Placement Assistant", layout="wide", initial_sidebar_state="collapsed")

# Light is the default (Raj's choice); the buttons switch it live.
st.session_state.setdefault("dark_mode",True)


def set_dark_mode(value):
    st.session_state.dark_mode = value


def clean_data(state):
    """Clean data: empty every input, parsed result and match."""
    for key in ("job_text", "job_url"):
        state[key] = ""
    for key in ("job", "candidate", "result"):
        state[key] = None
    state["resume_upload_id"] = state.get("resume_upload_id", 0) + 1


def auth_bar():
    with st.columns([1,2,1])[1]: render_auth(st,os.getenv)
def relevant_jobs():
    import urllib.parse
    skills = (st.session_state.get('candidate') or {}).get('skills') or []
    if not skills:
        return
        st.subheader('Relevant jobs for your skills')
        st.caption('Based on: ' + ', '.join(map(str, skills[:6])))
        q = urllib.parse.quote_plus(' '.join(map(str, skills[:4])) + ' jobs')
        cols = st.columns(3)
        cols[0].link_button('LinkedIn jobs', f'https://www.linkedin.com/jobs/search/?keywords={q}', use_container_width=True)
        cols[1].link_button('Indeed jobs', f'https://in.indeed.com/jobs?q={q}', use_container_width=True)
        cols[2].link_button('Google jobs', f'https://www.google.com/search?q={q}', use_container_width=True)

def match_preview(uploaded):
    """Animated skill preview shown where resume details used to be."""
    job, cand = st.session_state.get("job") or {}, st.session_state.get("candidate") or {}
    wanted = list(dict.fromkeys([*(job.get("required_skills") or []), *(job.get("preferred_skills") or [])]))
    wanted = [s for s in wanted if not is_soft_skill(s)]
    have = {str(s).strip().lower() for s in cand.get("skills") or []}
    skills = wanted or list(cand.get("skills") or []) or ["Python", "SQL", "FastAPI", "Streamlit", "Git", "Docker"]
    hit = sum(str(s).strip().lower() in have for s in wanted)
    pct = round(100 * hit / len(wanted)) if wanted and cand else 0
    chips = "".join(
        f'<span class="chip{" on" if str(s).strip().lower() in have else ""}" '
        f'style="animation-delay:{i * 90}ms">{"✓ " if str(s).strip().lower() in have else ""}{html.escape(str(s))}</span>'
        for i, s in enumerate(skills[:12]))
    title = f"{pct}% skill match ✦" if wanted and cand else "Ready to parse ✦" if uploaded else "Your match preview ✦"
    note = (f"{hit} of {len(wanted)} job skills found — calculate below for the official score." if wanted and cand
            else f"{uploaded.name} is in. Hit Parse and watch your skills light up." if uploaded
            else "Upload a resume, hit Parse, and your skills light up against the job.")
    try:
        svg = open('assets/user-searching.svg').read()
    except Exception:
        svg = '<div style="font-size:64px;text-align:center">🔍👤</div>'
    st.components.v1.html(svg + '<!-- user-searching-tojCzHtuR7 -->', height=200)
    st.markdown(f'<div class="preview"><div class="ring" style="--p:{pct}"><b>{pct}%</b></div>'
                f'<div><b>{title}</b><p>{html.escape(note)}</p><div class="chips">{chips}</div></div></div>',
                unsafe_allow_html=True)


DARK = st.session_state.dark_mode
# One palette drives both themes: black/white base, mint accent, pastels.
BG, CARD, TEXT, MUTED, LINE, LINK = (
    ("#050505", "#121212", "#ffffff", "#bdbdbd", "#2b2b2b", "#63f2b6")
    if DARK else
    ("#ffffff", "#ffffff", "#0a0a0a", "#555555", "#e6e6e0", "#0a7d6b")
)
MINT = "#4fe3c1"
PASTELS = ["#c8f7dc", "#ffe3c2", "#e3dcff", "#cfeaff", "#ffd9e8"]

st.markdown(f"""<style>
.stApp{{background:{BG};color:{TEXT};font-family:Inter,system-ui,-apple-system,'Segoe UI',sans-serif}}
.block-container{{max-width:1180px;padding-top:2.2rem}}
[data-testid=stSidebar]{{background:{CARD};border-right:1px solid {LINE}}}
[data-testid=stSidebar] *{{color:{TEXT}}}
a{{color:{LINK}!important}}
/* pill buttons everywhere */
.stButton>button,.stDownloadButton>button,[data-testid=stFileUploader] button{{
 border-radius:999px!important;min-height:48px;padding:.55rem 1.4rem;font-weight:700;
 transition:transform .18s ease,box-shadow .18s ease,background .18s ease}}
.stButton>button:hover,.stDownloadButton>button:hover{{transform:translateY(-1px);box-shadow:0 8px 24px rgba(99,242,182,.35)}}
button[kind=primary],button[kind=primary] *{{background:{MINT}!important;color:#000!important;border-color:{MINT}!important}}
button[kind=secondary]{{background:transparent!important;color:{TEXT}!important;border:1.5px solid {TEXT}!important}}
/* pill tabs + rounded inputs/cards */
[data-baseweb=tab-list]{{gap:.5rem;border-bottom:none}}
[role=tab],[data-baseweb=tab]{{border:1.5px solid {LINE};border-radius:999px;padding:.45rem 1.1rem;color:{TEXT}}}
[role=tab][aria-selected=true],[data-baseweb=tab][aria-selected=true]{{background:#000;color:#fff;border-color:{MINT}}}
textarea,input{{background:{CARD}!important;color:{TEXT}!important;border-radius:16px!important}}
textarea:focus,input:focus{{border-color:{MINT}!important;box-shadow:0 0 0 3px rgba(99,242,182,.35)!important}}
[data-testid=stVerticalBlockBorderWrapper]{{background:{CARD};border:1px solid {LINE};border-radius:24px;padding:.4rem .9rem}}
[data-testid=stAlert],[data-testid=stExpander]{{border-radius:16px}}
/* hero: bold sans + serif-italic mint word */
.hero{{animation:fadeUp .55s ease both;padding:.6rem 0 .2rem}}
.eyebrow{{display:inline-block;border:1.5px solid {TEXT};border-radius:999px;padding:.3rem .9rem;font-size:.78rem;font-weight:800;letter-spacing:.12em}}
.eyebrow i{{color:{LINK};font-style:normal}}
.hero h1{{font-size:clamp(2.4rem,5.2vw,4.2rem);line-height:1.04;font-weight:850;letter-spacing:-.03em;margin:.9rem 0}}
.hero h1 em{{font-family:Georgia,'Times New Roman',serif;font-style:italic;font-weight:500;color:{LINK}}}
.hero p{{color:{MUTED};font-size:1.12rem;max-width:640px}}
/* black latest-roles slider */
.roles{{background:#000;color:#fff;border:1px solid #222;border-radius:28px;padding:1.2rem 1.3rem;margin:1.4rem 0;animation:fadeUp .55s .08s ease both}}
.roles h3{{margin:0;font-size:1rem;letter-spacing:.14em}}
.roles h3 span{{color:{MINT}}}
.roles small{{color:#aaa}}
.track{{display:flex;gap:.9rem;overflow-x:auto;padding:.9rem .1rem .4rem;scroll-snap-type:x mandatory;scrollbar-width:thin}}
.role{{scroll-snap-align:start;flex:0 0 245px;color:#000;border-radius:20px;padding:1rem;animation:slideIn .5s ease both;transition:transform .18s ease}}
.role:hover{{transform:translateY(-3px)}}
.role b{{display:block;font-size:1.05rem;line-height:1.25;min-height:2.6em}}
.role .score{{display:inline-block;background:#000;color:{MINT};border-radius:999px;padding:.18rem .7rem;font-weight:800;margin:.45rem 0}}
.role span{{display:block;color:#444;font-size:.85rem}}
/* pastel feature cards */
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:.9rem;margin:.4rem 0 1.2rem}}
.card{{color:#000;border-radius:24px;padding:1.1rem 1.2rem;animation:fadeUp .55s ease both;transition:transform .18s ease}}
.st-key-light_btn button,.st-key-dark_btn button{{padding:.45rem .7rem!important;white-space:nowrap!important;animation:themeBlink 1.6s infinite}}
@keyframes themeBlink{{50%{{box-shadow:0 0 18px 5px #ff8c00}}}}
@media(max-width:640px){{[data-testid=stHorizontalBlock]:has(.st-key-light_btn){{flex-direction:row!important;flex-wrap:nowrap!important;justify-content:flex-end!important}}.st-key-light_btn button,.st-key-dark_btn button{{width:84px!important;height:44px!important;padding:0!important}}}}
.card:hover{{transform:translateY(-3px)}}
.card b{{font-size:1.05rem}}.card p{{color:#333;margin:.35rem 0 0}}
.preview{{display:flex;gap:1rem;align-items:center;background:linear-gradient(135deg,rgba(99,242,182,.18),transparent 55%),{CARD};border:1px dashed {MINT};border-radius:20px;padding:1rem;margin-top:.8rem;animation:fadeUp .55s ease both}}
.preview p{{color:{MUTED};margin:.25rem 0 .6rem;font-size:.9rem}}
.ring{{--p:0;flex:0 0 84px;height:84px;border-radius:50%;display:grid;place-items:center;background:conic-gradient({MINT} calc(var(--p)*1%),{LINE} 0);position:relative;animation:pulse 2.4s ease-in-out infinite}}
.ring:before{{content:"";position:absolute;inset:9px;border-radius:50%;background:{CARD}}}
.ring b{{position:relative}}
.chips{{display:flex;flex-wrap:wrap;gap:.4rem}}
.chip{{border:1px solid {LINE};border-radius:999px;padding:.22rem .65rem;font-size:.82rem;color:{MUTED};animation:float 3s ease-in-out infinite alternate}}
.chip.on{{background:{MINT};color:#000;border-color:{MINT};font-weight:800}}
[data-testid="stSidebar"],[data-testid="collapsedControl"]{{display:none}}@keyframes float{{from{{transform:translateY(0)}}to{{transform:translateY(-4px)}}}}
@keyframes pulse{{50%{{box-shadow:0 0 0 8px rgba(99,242,182,.15)}}}}
@keyframes fadeUp{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes slideIn{{from{{opacity:0;transform:translateX(26px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style>""", unsafe_allow_html=True)


@st.cache_data(ttl=30, show_spinner=False)
def get_matches():
    """Saved matches (newest first); [] when the backend is unreachable."""
    try:
        r = requests.get(f"{API}/matches", timeout=10)
        return r.json() if r.ok and isinstance(r.json(), list) else []
    except requests.RequestException:
        return []


def roles_slider():
    """Honest slider: real roles already checked here, not job listings."""
    seen, cards = set(), []
    for m in get_matches():
        role = str(m.get("role") or "").strip()
        if not role or role.lower() in seen:
            continue
        seen.add(role.lower())
        score = m.get("score")
        score = f"{score:g}% match" if isinstance(score, (int, float)) else "Checked"
        cards.append(
            f'<div class="role" style="background:{PASTELS[len(cards) % len(PASTELS)]};'
            f'animation-delay:{len(cards) * 70}ms"><b>{html.escape(role)}</b>'
            f'<span class="score">{score}</span>'
            f'<span>{html.escape(str(m.get("fit") or ""))} · '
            f'{html.escape(str(m.get("created_at") or "")[:10])}</span></div>')
        if len(cards) == 8:
            break
    if not cards:
        cards = ['<div class="role" style="background:#c8f7dc"><b>No roles checked yet</b>'
                 '<span>Parse a job and resume below — it will appear here.</span></div>']
    st.markdown(
        '<section class="roles"><h3><span>●</span> LATEST CHECKED ROLES</h3>'
        '<small>Real saved matches from this app — not live job listings. Scroll →</small>'
        f'<div class="track">{"".join(cards)}</div></section>',
        unsafe_allow_html=True)


# ---------- theme toggle (light by default, no sidebar) ----------
if not st.session_state.get("user"):   
    st.write("")
    _, light_col, dark_col = st.columns([4, 1, 1])
    light_col.button("☀️ Light", on_click=set_dark_mode, args=(False,), width="stretch",
                    type="secondary" if DARK else "primary", key="light_btn")
    dark_col.button("🌙 Dark", on_click=set_dark_mode, args=(True,), width="stretch",
                    type="primary" if DARK else "secondary", key="dark_btn")

# ---------- hero + slider + feature cards ----------
st.markdown("""<div class="hero"><span class="eyebrow"><i>●</i> AI JOB PLACEMENT ASSISTANT</span>
<h1>Match your resume to the <em>right role</em> — in minutes.</h1>
<p>Paste a job description or a Google Docs link, add a resume, and get a match score.</p></div>""",
            unsafe_allow_html=True)
st.caption("Created by Rishabh Raj")
auth_bar()
if not st.session_state.get("user"): st.stop()
if not st.session_state.get("welcomed"):
        st.session_state.welcomed = True
        st.session_state.dark_mode = False
        st.rerun()
roles_slider()
st.markdown(
    '<div class="cards">' + "".join(
        f'<div class="card" style="background:{c};animation-delay:{i * 70}ms">'
        f"<b>{t}</b><p>{d}</p></div>"
        for i, (c, t, d) in enumerate([
            (PASTELS[0], "1 · Parse the job", "Skills, role and requirements, structured."),
            (PASTELS[2], "2 · Parse the resume", "Upload a PDF, DOCX or TXT resume."),
            (PASTELS[1], "3 · See your score", "Match %, matched and missing skills."),
        ])) + "</div>", unsafe_allow_html=True)

match_tab, history_tab, how_tab = st.tabs(["Match", "History", "How it works"])

with match_tab:
    job_col, resume_col = st.columns(2, gap="large")
    with job_col:
        with st.container(border=True):
            st.subheader("1. Job description")
            st.text_area("Paste the job description", key="job_text", height=180,
                         placeholder="Python Developer at Acme. Skills: Python, SQL...")
            st.text_input(
                "Or paste a Google Docs / Drive link", key="job_url",
                placeholder="https://docs.google.com/document/d/...",
                help="Share the doc as 'Anyone with the link can view' first.")
    with resume_col:
        with st.container(border=True):
            st.subheader("2. Resume")
            uploaded = st.file_uploader(
                "Upload a resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"],
                key=f"resume_upload_{st.session_state.get('resume_upload_id', 0)}")
            match_preview(uploaded)

    # One Parse button for both sides; Clean data sits below it.
    if st.button("Parse", type="primary", width="stretch"):
        st.session_state.job = st.session_state.candidate = st.session_state.result = None
        job_payload = (
            {"url": st.session_state.job_url.strip()}
            if st.session_state.job_url.strip()
            else {"text": st.session_state.job_text}
            if st.session_state.job_text.strip() else None)
        if job_payload:
            with st.spinner("Parsing the job description..."):
                try:
                    r = requests.post(f"{API}/parse-job", json=job_payload, timeout=60)
                    if r.ok:
                        st.session_state.job = r.json()
                    else:
                        st.error(r.json().get("detail", r.text))
                except requests.RequestException:
                    st.error("Could not reach the backend.")
        else:
            st.warning("Paste a job description or a Google Docs link first.")
        if uploaded is not None:
            with st.spinner("Parsing the resume..."):
                try:
                    kwargs = {"files": {"file": (uploaded.name, uploaded.getvalue())}}
        
                    r = requests.post(f"{API}/parse-resume", timeout=60, **kwargs)
                    if r.ok:
                        st.session_state.candidate = r.json()
                    else:
                        st.error(r.json().get("detail", r.text))
                except requests.RequestException:
                    st.error("Could not reach the backend.")
        else:
            st.warning("Upload a resume first.")
    st.button("Clean data", key="clean_data", on_click=clean_data,
              args=(st.session_state,), width="stretch")

    job, candidate = st.session_state.get("job"), st.session_state.get("candidate")
    if job or candidate:
        parsed_job_col, parsed_resume_col = st.columns(2, gap="large")
        if job:
            with parsed_job_col:
                company = job.get("company_name") or job.get("company")
                st.success(f"Job parsed: {job.get('role')} at {company}")
                render_parsed(job)
                st.download_button("Download job JSON", json.dumps(job, indent=2),
                                   "job.json", "application/json")
        if candidate:
            with parsed_resume_col:
                st.success(f"Resume parsed: {candidate.get('name')}")
                render_parsed(candidate, 'resume')
                st.download_button("Download resume JSON", json.dumps(candidate, indent=2),
                                   "resume.json", "application/json")

    st.subheader("3. Match score")
    relevant_jobs()
    if st.button("Calculate match score", type="primary", width="stretch"):
        if not job or not candidate:
            st.warning("Parse a job and a resume first.")
        else:
            with st.spinner("Calculating the match..."):
                try:
                    r = requests.post(f"{API}/match", timeout=60,
                                        json={"job": job, "candidate": candidate})
                    if r.ok:
                        st.session_state.result = r.json()
                        get_matches.clear()  # slider + history show the new role
                    else:
                        st.error(r.json().get("detail", r.text))
                except requests.RequestException:
                    st.error("Could not reach the backend.")

    result = st.session_state.get("result")
    if result:
        score = result.get("score", 0)
        st.metric("Match score", f"{score}%")
        st.progress(min(max(score, 0), 100) / 100)
        st.write(f"**Fit:** {result.get('fit')}")
        render_match(result)
        st.download_button("Download match JSON", json.dumps(result, indent=2),
                           "match.json", "application/json")

with history_tab:
    st.subheader("Past matches")
    matches = get_matches()
    if matches:
        st.dataframe(matches, width="stretch", hide_index=True)
    else:
        st.info("No matches yet. Calculate a match score first.")

with how_tab:
    st.markdown("""
    1. **Job description** — paste the text, or a Google Docs / Drive link
       (share it as *Anyone with the link can view*).
    2. **Resume** — upload a PDF, DOCX or TXT file.
    3. Click **Parse** — the job and resume become structured data.
    4. Click **Calculate match score** to see the score, matched skills and
       missing skills. Every match is saved in **History**.
    """)
