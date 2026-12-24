import html
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@1,9..144,500;1,9..144,650&family=Inter:wght@400;500;600;700;800&display=swap');
.pd-card{font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;background:linear-gradient(150deg,rgba(79,227,193,.20),rgba(255,233,164,.22) 55%,rgba(255,194,209,.20));border:1.5px solid rgba(14,159,130,.35);border-radius:22px;padding:22px 24px;margin:14px 0 20px;box-shadow:0 10px 28px rgba(14,159,130,.13)}
.pd-kicker{font-size:.72rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:#0e9f82;margin-bottom:4px}
.pd-title{font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:650;font-size:1.65rem;line-height:1.2;color:inherit;margin:0 0 4px}
.pd-sub{font-size:1rem;font-weight:600;color:#0e9f82;margin-bottom:14px}
.pd-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.pd-field{background:rgba(255,255,255,.55);border:1px solid rgba(14,159,130,.20);border-radius:16px;padding:12px 14px}
.pd-label{font-size:.68rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:#0e9f82;margin-bottom:5px}
.pd-label::after{content:' →'}
.pd-value{font-size:.98rem;font-weight:600;line-height:1.55;color:inherit;overflow-wrap:anywhere}
.pd-value a{color:#0e9f82;font-weight:700}
.pd-section{margin-top:16px}
.pd-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.pd-chip{background:#111;color:#fff;border-radius:999px;padding:6px 13px;font-size:.86rem;font-weight:650;line-height:1.3}
.pd-chip:nth-child(3n+2){background:#0e9f82}
.pd-chip:nth-child(3n){background:#f4c95d;color:#111}
.pd-list{margin:8px 0 0;padding-left:20px;font-size:.98rem;font-weight:550;line-height:1.65}
.pd-text{font-size:.99rem;font-weight:500;line-height:1.7;margin-top:6px}
.pd-item{background:rgba(255,255,255,.55);border:1px solid rgba(14,159,130,.20);border-radius:16px;padding:12px 14px;margin-top:10px}
.pd-item b{font-size:1rem}
.pd-muted{opacity:.72;font-size:.9rem;font-weight:550}
</style>
"""

ORDER = ['role','company','location','salary','employment_type','experience_required','education_required','name','email','phone','linkedin','github','portfolio','total_experience_years']
CHIPS = {'skills','required_skills','preferred_skills','languages','certifications','tools','technologies'}
SKIP = {'role','company','name'}

def _label(k):
    return k.replace('_',' ').strip().title()

def _esc(v):
    s = html.escape(str(v).strip())
    if s.startswith('http'):
        return f'<a href="{s}" target="_blank">{s}</a>'
    return s

def _empty(v):
    return v is None or v == '' or v == [] or v == {}

def _field(k, v):
    return f'<div class="pd-field"><div class="pd-label">{_label(k)}</div><div class="pd-value">{_esc(v)}</div></div>'

def _item(v):
    if not isinstance(v, dict):
        return f'<div class="pd-item">{_esc(v)}</div>'
    parts = []
    for k, val in v.items():
        if _empty(val):
            continue
        if isinstance(val, list):
            val = ', '.join(str(x) for x in val)
        parts.append(f'<div><span class="pd-muted">{_label(k)} →</span> <b>{_esc(val)}</b></div>')
    return '<div class="pd-item">' + ''.join(parts) + '</div>' if parts else ''

def render_parsed(data, kind='job'):
    if not isinstance(data, dict) or not data:
        st.info('No parsed details yet.')
        return
    title = data.get('role') or data.get('name') or ('Job details' if kind == 'job' else 'Candidate details')
    sub = data.get('company') or data.get('email') or ''
    keys = [k for k in ORDER if k in data] + [k for k in data if k not in ORDER]
    grid, sections = [], []
    for k in keys:
        v = data.get(k)
        if k in SKIP or _empty(v):
            continue
        if k in CHIPS and isinstance(v, list):
            chips = ''.join(f'<span class="pd-chip">{_esc(x)}</span>' for x in v if str(x).strip())
            sections.append(f'<div class="pd-section"><div class="pd-label">{_label(k)} ({len(v)})</div><div class="pd-chips">{chips}</div></div>')
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            sections.append(f'<div class="pd-section"><div class="pd-label">{_label(k)}</div>' + ''.join(_item(x) for x in v) + '</div>')
        elif isinstance(v, list):
            items = ''.join(f'<li>{_esc(x)}</li>' for x in v if str(x).strip())
            sections.append(f'<div class="pd-section"><div class="pd-label">{_label(k)}</div><ul class="pd-list">{items}</ul></div>')
        elif isinstance(v, dict):
            sections.append(f'<div class="pd-section"><div class="pd-label">{_label(k)}</div>{_item(v)}</div>')
        elif len(str(v)) > 90:
            sections.append(f'<div class="pd-section"><div class="pd-label">{_label(k)}</div><div class="pd-text">{_esc(v)}</div></div>')
        else:
            grid.append(_field(k, v))
    kicker = 'Parsed job' if kind == 'job' else 'Parsed resume'
    body = f"<div class='pd-grid'>{''.join(grid)}</div>" if grid else ''
    st.markdown(CSS + f'<div class="pd-card"><div class="pd-kicker">{kicker}</div><div class="pd-title">{_esc(title)}</div>' + (f'<div class="pd-sub">{_esc(sub)}</div>' if sub else '') + body + ''.join(sections) + '</div>', unsafe_allow_html=True)

def render_match(result):
    matched = ', '.join(result.get('matched_skills') or []) or 'None'
    missing = ', '.join(result.get('missing_skills') or []) or 'None'
    soft = ', '.join(result.get('soft_skills') or []) or 'None'
    found = ', '.join(result.get('soft_skills_found') or []) or 'None'
    st.write('**Matched technical skills:**', matched)
    st.write('**Missing technical skills:**', missing)
    st.write('**Soft skills (separate, not counted in score):**', soft)
    st.write('**Soft skills found in resume:**', found)
