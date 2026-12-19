from base64 import b64encode
from pathlib import Path
import streamlit as st
import views
from components import attribution

PAGES = [
    ("Executive Overview","space_dashboard", views.overview),
    ("Employee Experience","groups", views.experience),
    ("Longitudinal Trends","timeline", views.trends),
    ("Retention Insights","track_changes", views.retention),
    ("AI Feedback Analysis","forum", views.feedback),
    ("Research & Measurement","science", views.research),
    ("Data Privacy & Governance","shield", views.governance),
]


def choose(index):
    st.session_state.screen = index


def navigate(data):
    current = st.session_state.get("screen",0)
    with st.sidebar:
        logo = b64encode(Path(__file__).with_name("meridian_brand_logo.png").read_bytes()).decode("ascii")
        st.html(f'<div class="lockup"><img alt="Meridian Workforce Solutions" src="data:image/png;base64,{logo}"></div>')
        for i,(label,icon,_) in enumerate(PAGES):
            if i==5:
                st.html('<div class="separator"></div>')
            st.button(label,icon=f":material/{icon}:",type="secondary" if current!=i else "primary",
                      width="stretch",key=f"page{i}",on_click=choose,args=(i,))
        attribution()
    PAGES[current][2](data)
    st.html('<div class="foot">Synthetic employee survey &nbsp; / &nbsp; Aggregate reporting only</div>')
