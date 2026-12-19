"""Display helpers use escaped labels and explicit numeric formats."""
from html import escape
import streamlit as st
from privacy import WAVES, CAUTION, HIDDEN


def choice(label,options,key,default=None):
    def keep_selection():
        if st.session_state[key] is None:
            st.session_state[key] = previous
    previous = st.session_state.get(key) or default or options[0]
    selected = st.segmented_control(label,options,default=default or options[0],
                                    label_visibility="collapsed",key=key,on_change=keep_selection)
    return selected or default or options[0]


def title(name, description, wave=False):
    def render(text):
        st.html(f'<div class="intro"><h1>{name}</h1><p>{text}</p></div>')
    if not wave:
        render(description)
        return
    left,right=st.columns([4,1],vertical_alignment="center")
    with right:
        period=choice("Survey wave",WAVES,"period_"+name,st.session_state.get("period",WAVES[-1]))
        st.session_state.period=period
    with left:
        render(description(period) if callable(description) else description)
    return period


def head(text, detail=""):
    st.html(f'<div class="section"><h2>{text}</h2><p>{detail}</p></div>')


def note(text, caution=False):
    st.html(f'<div class="note {"warn" if caution else ""}">{text}</div>')


def caption(text):
    st.html(f'<div class="caption">{escape(text)}</div>')


def metrics(*values):
    cells=[]
    for label,value,detail,delta in values:
        marker=f'<span class="delta">{delta}</span>' if delta else ""
        cells.append(f'<div class="metric">{label}<div class="value">{value}{marker}</div><small>{detail}</small></div>')
    st.html('<div class="summary">'+"".join(cells)+'</div>')


def table(headers, rows, highlight=None):
    def td(j,x):
        attr = ' class="caution"' if x in (CAUTION,HIDDEN,"Caution") else ""
        if not attr and j==highlight:
            attr = ' class="strong"'
        return f'<td{attr}>{escape(str(x))}</td>'
    header = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = "".join("<tr>"+"".join(td(j,x) for j,x in enumerate(row))+"</tr>" for row in rows)
    st.html(f'<div class="swipe">Scroll table horizontally for more columns →</div><div class="sheet" tabindex="0"><table><thead><tr>{header}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def policies(items):
    thresholds = "".join(f'<div><strong>{name}</strong>{body}</div>' for name,body in items[:3])
    rules = "".join(f'<div><dt>{name}</dt><dd>{body}</dd></div>' for name,body in items[3:])
    st.html(f'<div class="thresholds">{thresholds}</div><dl class="rules">{rules}</dl>')


AUTHOR = "Chinyere E. Ugwuanyi"
REPOSITORY = "https://github.com/ChinyereEU/employee-listening-organizational-health"
LINKEDIN = "https://www.linkedin.com/in/chinyere-ugwuanyi"


def attribution(about=False):
    links = (f'<a href="{REPOSITORY}" target="_blank" rel="noopener noreferrer">GitHub</a>'
             f' &nbsp;·&nbsp; <a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">LinkedIn</a>')
    if about:
        st.html(f"""<div class="section about"><h2>About the Project</h2>
            <p>{AUTHOR} created this independent analytics portfolio project.
            Meridian Workforce Solutions is a fictional organization. All survey responses and
            comments are synthetic. The platform demonstrates how to interpret survey trends
            and model estimates while protecting respondent privacy.</p>{links}</div>""")
    else:
        st.html(f'<div class="source">Synthetic survey data<br>By {AUTHOR}<br>{links}</div>')
