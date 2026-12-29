import html, os, textwrap, urllib.parse
import requests
import streamlit as st
from auth import render_auth, render_top_bar
from parsed_card import render_parsed, render_match
from soft_skills import is_soft_skill

API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="AI Job Placement Assistant", layout="wide",
                   initial_sidebar_state="collapsed")

# Apple-style light theme (design.md): white / #F5F5F7, blue pill actions,
# flat surfaces, no shadows. Light only.
st.markdown("""<style>
.stApp{background:#fff;color:#1d1d1f;
 font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text",
 "Helvetica Neue",Helvetica,Arial,sans-serif}
.block-container{max-width:980px;padding-top:3.4rem}
[data-testid="stHeader"],[data-testid="stSidebar"],[data-testid="collapsedControl"]{display:none}
a{color:#0066cc!important;text-decoration:none}
.stButton>button,.stDownloadButton>button,.stLinkButton>a{
 border-radius:999px!important;min-height:44px;padding:.55rem 1.5rem;
 font-weight:500;font-size:17px;box-shadow:none!important}
button[kind="primary"],button[kind="primary"] *{
 background:#0071e3!important;color:#fff!important;border-color:#0071e3!important}
button[kind="secondary"]{background:#fff!important;color:#0066cc!important;
 border:1px solid #d2d2d7!important}
[data-baseweb="tab-list"]{gap:1.4rem;border-bottom:1px solid #d2d2d7}
[role="tab"]{color:#1d1d1f;font-size:17px;padding:.5rem .1rem}
[role="tab"][aria-selected="true"]{color:#0071e3}
textarea,input{background:#fff!important;color:#1d1d1f!important;
 border-radius:12px!important;border-color:#d2d2d7!important}
[data-testid="stVerticalBlockBorderWrapper"]{background:#f5f5f7;border:none!important;
 border-radius:18px;padding:.6rem 1rem 1.1rem}
[data-testid="stFileUploaderDropzone"]{background:#f5f5f7;border-radius:12px}
.hero{text-align:center;padding:.7rem 0 1.4rem}
.hero .new{color:#b64400;font-size:13px;font-weight:600}
.hero h1{font-size:clamp(2.6rem,6vw,4rem);line-height:1.05;font-weight:700;
 letter-spacing:-.025em;margin:.5rem 0}
.hero p{font-size:21px;line-height:1.4;margin:0}
.upload{background:#f5f5f7;border-radius:28px;padding:1.4rem 1.4rem .6rem}
.step{font-size:12px;color:#86868b;font-weight:600;letter-spacing:.08em}
.result{background:#f5f5f7;border-radius:28px;padding:2.4rem 1.6rem;
 text-align:center;margin:1.6rem 0}
.result h2{font-size:clamp(2.2rem,5vw,3.2rem);letter-spacing:-.02em;margin:0}
.result p{font-size:19px}
.jobs{background:#000;color:#f5f5f7;border-radius:28px;padding:2.6rem 1.6rem;
 text-align:center;margin:1.6rem 0}
.jobs h2{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.02em;margin:0;color:#f5f5f7}
.jobs p{font-size:19px;color:#f5f5f7}
.jobs a{color:#2997ff!important}
.small{color:#86868b;font-size:12px;text-align:center}
.chips{display:flex;flex-wrap:wrap;gap:.32rem;justify-content:center;
 padding:.15rem 0 .55rem;max-width:100%}
.chip{border:1px solid #d2d2d7;border-radius:999px;padding:.16rem .55rem;
 font-size:.78rem;line-height:1.35;color:#86868b;white-space:nowrap}
.chip.on{background:#0071e3;color:#fff;border-color:#0071e3}
.st-key-topnav{position:fixed;top:0;left:0;right:0;z-index:999;
 background:rgba(22,22,23,.8);backdrop-filter:blur(14px);
 padding:7px 22px}
.st-key-topnav p,.st-key-topnav div{color:#f5f5f7!important;font-size:12px;margin:0}
.st-key-topnav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;
 align-items:center;gap:.5rem}
.st-key-topnav [data-testid="stColumn"]{min-width:0!important}
.st-key-topnav button{background:#0071e3!important;color:#fff!important;
 border:none!important;border-radius:999px!important;min-height:30px!important;
 height:30px;padding:0 14px!important;font-size:12px!important;font-weight:500;
 line-height:1;box-shadow:none!important;white-space:nowrap;width:max-content}
.st-key-topnav button:hover{background:#0077ed!important;color:#fff!important}
.st-key-topnav button p{font-size:12px!important;color:#fff!important}
[data-testid="stFileUploaderDropzoneInstructions"]{display:none!important}
/* Equal-height upload cards inside one grey module (desktop) */
.st-key-upload_module{background:#f5f5f7;border-radius:28px;
 padding:1.2rem 1.2rem .4rem;margin-bottom:1rem}
.st-key-upload_module [data-testid="stHorizontalBlock"]{align-items:stretch}
.st-key-resume_card,.st-key-job_card{background:#fff;border-radius:18px;
 height:100%}
.st-key-resume_card [data-testid="stFileUploaderDropzone"]{
 min-height:118px;align-items:center}
@media(min-width:641px){
 .st-key-upload_module [data-testid="stColumn"]{display:flex}
 .st-key-upload_module [data-testid="stColumn"]>div{flex:1;display:flex}
 .st-key-resume_card,.st-key-job_card{flex:1;min-height:400px}
 .st-key-resume_card [data-testid="stVerticalBlock"],
 .st-key-job_card [data-testid="stVerticalBlock"]{height:100%}
 .st-key-resume_card [data-testid="stElementContainer"]:last-child{
  margin-top:auto}}
@media(max-width:640px){.st-key-upload_module{padding:.8rem .8rem .2rem}
 .st-key-resume_card,.st-key-job_card{height:auto;min-height:0}}
.st-key-clean_data{display:flex;justify-content:center;width:100%;margin:0 auto}
.st-key-clean_data button{background:transparent!important;border:none!important;
 color:#0066cc!important;min-height:32px!important;height:32px;
 padding:.2rem .8rem!important;font-size:14px!important;font-weight:400}
.st-key-clean_data button:hover{text-decoration:underline}
[data-testid="stExpander"]{border:1px solid #e8e8ed!important;border-radius:16px!important;
 background:#fff;margin-top:.7rem}
[data-testid="stExpander"] summary{font-size:16px;font-weight:600;color:#1d1d1f}
@media(max-width:640px){.hero p{font-size:18px}
 .st-key-topnav{padding:7px 10px}
 .st-key-topnav p,.st-key-topnav div{font-size:11px;white-space:nowrap}
 .st-key-topnav [data-testid="stHorizontalBlock"]{gap:.35rem}
 .st-key-topnav button{padding:0 10px!important;white-space:nowrap;
  width:max-content;max-width:none}}
</style>""", unsafe_allow_html=True)


def clean_data(state):
    for key in ("job_text", "job_url"):
        state[key] = ""
    for key in ("job", "candidate", "result"):
        state[key] = None
    state["resume_upload_id"] = state.get("resume_upload_id", 0) + 1


@st.cache_data(ttl=30, show_spinner=False)
def get_matches():
    try:
        r = requests.get(f"{API}/matches", timeout=10)
        return r.json() if r.ok and isinstance(r.json(), list) else []
    except requests.RequestException:
        return []


def report_text(job, candidate, result):
    """Readable match report (plain text; also used for the PDF)."""
    lines = ["Match Report", "=" * 40, "",
             f"Score: {result.get('score', 0)}%",
             f"Fit: {result.get('fit') or '-'}", "",
             "Matched skills: " + (", ".join(result.get("matched_skills") or []) or "None"),
             "Missing skills: " + (", ".join(result.get("missing_skills") or []) or "None"),
             "Soft skills (separate, not counted in score): "
             + (", ".join(result.get("soft_skills") or []) or "None"), "",
             "Resume details", "-" * 40]
    for k in ("name", "email", "phone", "total_experience_years", "skills"):
        if candidate.get(k):
            v = candidate[k]
            lines.append(f"{k.replace('_', ' ').title()}: "
                         + (", ".join(map(str, v)) if isinstance(v, list) else str(v)))
    lines += ["", "Job details", "-" * 40]
    for k in ("role", "company", "company_name", "location",
              "required_skills", "preferred_skills"):
        if job.get(k):
            v = job[k]
            lines.append(f"{k.replace('_', ' ').title()}: "
                         + (", ".join(map(str, v)) if isinstance(v, list) else str(v)))
    lines += ["", "Scoring: 90% required skills + 10% preferred skills.",
              "Created by Rishabh Raj - AI Job Placement Assistant"]
    return "\n".join(lines)


def report_pdf(text):
    """Small stdlib-only PDF writer (no new dependency)."""
    wrapped = []
    for line in text.splitlines():
        wrapped += textwrap.wrap(line, 92) or [""]
    pages = [wrapped[i:i + 46] for i in range(0, len(wrapped), 46)] or [[]]
    objs, offsets = [], []

    def esc(s):
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") \
                .encode("latin-1", "replace").decode("latin-1")

    content_ids = []
    for page in pages:
        stream = "BT /F1 12 Tf 50 790 Td 16 TL " + " ".join(
            f"({esc(line)}) Tj T*" for line in page) + " ET"
        content_ids.append(stream)
    # 1 catalog, 2 pages, 3 font, then page+content pairs
    kids = " ".join(f"{4 + 2 * i} 0 R" for i in range(len(pages)))
    objs.append("<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>")
    objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    for i, stream in enumerate(content_ids):
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
                    f"/Contents {5 + 2 * i} 0 R /Resources << /Font << /F1 3 0 R >> >> >>")
        objs.append(f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    for i, obj in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{obj}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF").encode()
    return bytes(out)


def relevant_jobs():
    skills = (st.session_state.get("candidate") or {}).get("skills") or []
    st.markdown('<section class="jobs" id="jobs"><h2>Jobs that fit you.</h2>'
                '<p>Relevant roles. Direct apply links.</p></section>',
                unsafe_allow_html=True)
    if not skills:
        st.caption("See your match first — job links use your resume skills.")
        return
    st.caption("Based on: " + ", ".join(map(str, skills[:6])))
    q = urllib.parse.quote_plus(" ".join(map(str, skills[:4])) + " jobs")
    cols = st.columns(3)
    cols[0].link_button("LinkedIn jobs",
                        f"https://www.linkedin.com/jobs/search/?keywords={q}",
                        use_container_width=True)
    cols[1].link_button("Indeed jobs", f"https://in.indeed.com/jobs?q={q}",
                        use_container_width=True)
    cols[2].link_button("Google jobs", f"https://www.google.com/search?q={q}",
                        use_container_width=True)


def match_preview(uploaded):
    job = st.session_state.get("job") or {}
    cand = st.session_state.get("candidate") or {}
    wanted = [s for s in dict.fromkeys(
        [*(job.get("required_skills") or []), *(job.get("preferred_skills") or [])])
        if not is_soft_skill(s)]
    have = {str(s).strip().lower() for s in cand.get("skills") or []}
    skills = wanted or list(cand.get("skills") or []) or \
        ["Python", "SQL", "FastAPI", "Streamlit", "Git", "Docker"]
    chips = "".join(
        f'<span class="chip{" on" if str(s).strip().lower() in have else ""}">'
        f'{"✓ " if str(s).strip().lower() in have else ""}{html.escape(str(s))}</span>'
        for s in skills[:12])
    st.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)


render_top_bar(st, os.getenv)
st.markdown("""<div class="hero"><h1>Your resume.<br>Matched beautifully.</h1>
<p>Upload once. See your fit in seconds.</p></div>""", unsafe_allow_html=True)

with st.columns([1, 2, 1])[1]:
    render_auth(st, os.getenv)
if not st.session_state.get("user"):
    st.stop()

# No duplicate tab row under the hero: Match is the page itself;
# History / How it works live in expanders below the jobs section.

with st.container(key="upload_module"):
    resume_col, job_col = st.columns(2, gap="medium")
with resume_col:
    with st.container(border=True, key="resume_card"):
        st.markdown('<div class="step">STEP 1</div>', unsafe_allow_html=True)
        st.subheader("Resume")
        st.caption("PDF or DOCX. Read with AI.")
        uploaded = st.file_uploader(
            "Choose file", type=["pdf", "docx", "txt"],
            key=f"resume_upload_{st.session_state.get('resume_upload_id', 0)}")
        st.caption("PDF, DOCX, TXT")
        match_preview(uploaded)
with job_col:
    with st.container(border=True, key="job_card"):
        st.markdown('<div class="step">STEP 2</div>', unsafe_allow_html=True)
        st.subheader("Job description")
        st.caption("Paste text, link or PDF.")
        st.text_area("Paste the job description", key="job_text", height=118,
                     placeholder="Paste job title, skills and responsibilities...")
        st.text_input("Or paste a Google Docs / Drive link", key="job_url",
                      placeholder="https://docs.google.com/document/d/...",
                      help="Share the doc as 'Anyone with the link can view' first.")
if st.button("See my match", type="primary", width="stretch"):
    st.session_state.job = st.session_state.candidate = st.session_state.result = None
    job_payload = ({"url": st.session_state.job_url.strip()}
                   if st.session_state.job_url.strip()
                   else {"text": st.session_state.job_text}
                   if st.session_state.job_text.strip() else None)
    if not job_payload:
        st.warning("Paste a job description or a Google Docs link first.")
    elif uploaded is None:
        st.warning("Upload a resume first.")
    else:
        with st.spinner("Reading your resume and the job..."):
            try:
                r = requests.post(f"{API}/parse-job", json=job_payload, timeout=60)
                if r.ok:
                    st.session_state.job = r.json()
                else:
                    st.error(r.json().get("detail", r.text))
                r = requests.post(f"{API}/parse-resume", timeout=60,
                                  files={"file": (uploaded.name,
                                                  uploaded.getvalue())})
                if r.ok:
                    st.session_state.candidate = r.json()
                else:
                    st.error(r.json().get("detail", r.text))
            except requests.RequestException:
                st.error("Could not reach the backend.")
        if st.session_state.job and st.session_state.candidate:
            with st.spinner("Seeing your match..."):
                try:
                    r = requests.post(f"{API}/match", timeout=60, json={
                        "job": st.session_state.job,
                        "candidate": st.session_state.candidate})
                    if r.ok:
                        st.session_state.result = r.json()
                        get_matches.clear()
                    else:
                        st.error(r.json().get("detail", r.text))
                except requests.RequestException:
                    st.error("Could not reach the backend.")
with st.columns([2, 1, 2])[1]:
    st.button("Clean data", key="clean_data", on_click=clean_data,
              args=(st.session_state,))

job, candidate = st.session_state.get("job"), st.session_state.get("candidate")
if job or candidate:
    job_col2, resume_col2 = st.columns(2, gap="large")
    if job:
        with job_col2:
            company = job.get("company_name") or job.get("company")
            st.success(f"Job details ready: {job.get('role')} at {company}")
            render_parsed(job)
    if candidate:
        with resume_col2:
            st.success(f"Resume details ready: {candidate.get('name')}")
            render_parsed(candidate, "resume")

result = st.session_state.get("result")
if result:
    score = result.get("score", 0)
    st.markdown(f'<div class="result"><h2>{score}% match.</h2>'
                f'<p>{html.escape(str(result.get("fit") or ""))}</p></div>',
                unsafe_allow_html=True)
    st.progress(min(max(score, 0), 100) / 100)
    cols = st.columns(2)
    cols[0].metric("Required skills", "90%")
    cols[1].metric("Preferred skills", "10%")
    render_match(result)
    text = report_text(job or {}, candidate or {}, result)
    st.markdown("### Your report, ready to read.")
    st.caption("Score, skills and job details in one clean report.")
    st.download_button("Download report", report_pdf(text),
                       "match-report.pdf", "application/pdf",
                       type="primary", width="stretch")
    st.download_button("Download as text", text, "match-report.txt",
                       "text/plain", width="stretch")
relevant_jobs()

with st.expander("History — past matches"):
    st.subheader("Past matches")
    matches = get_matches()
    if matches:
        st.dataframe(matches, width="stretch", hide_index=True)
    else:
        st.info("No matches yet. See your match first.")

with st.expander("How it works"):
    st.markdown("""
    1. **Resume** — upload a PDF, DOCX or TXT file.
    2. **Job description** — paste the text, or a Google Docs / Drive link
       (share it as *Anyone with the link can view*).
    3. Click **See my match** — score, matched skills and missing skills.
       Scoring is 90% required skills + 10% preferred skills; soft skills
       are shown separately. Every match is saved in **History**.
    """)

st.markdown('<p class="small">Created by '
            '<a href="https://github.com/RishabhRaj7061" target="_blank">'
            'Rishabh Raj</a> · Python &amp; AI Developer</p>',
            unsafe_allow_html=True)
