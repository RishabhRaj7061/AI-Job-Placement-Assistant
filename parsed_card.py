import html
import streamlit as st

CSS = """
<style>
.pd-card{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Arial,sans-serif;background:#f5f5f7;border-radius:18px;padding:22px 24px;margin:14px 0 20px;color:#1d1d1f}
.pd-kicker{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#86868b;margin-bottom:4px}
.pd-title{font-size:28px;font-weight:700;letter-spacing:-.02em;line-height:1.15;margin:0 0 4px}
.pd-sub{font-size:17px;color:#86868b;margin-bottom:14px}
.pd-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.pd-field{background:#fff;border-radius:12px;padding:12px 14px}
.pd-label{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#86868b;margin-bottom:5px}
.pd-value{font-size:17px;line-height:1.47;overflow-wrap:anywhere}
.pd-value a{color:#0066cc}
.pd-section{margin-top:16px}
.pd-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.pd-chip{background:#fff;border:1px solid #d2d2d7;color:#1d1d1f;border-radius:999px;padding:6px 13px;font-size:14px}
.pd-list{margin:8px 0 0;padding-left:20px;line-height:1.6}
.pd-text{line-height:1.6;margin-top:6px}
.pd-item{background:#fff;border-radius:12px;padding:12px 14px;margin-top:10px}
.pd-muted{color:#86868b}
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
        st.info('No details yet.')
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
    kicker = 'Job details' if kind == 'job' else 'Resume details'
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
