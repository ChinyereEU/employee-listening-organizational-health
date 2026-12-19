"""Meridian | employee listening. Start from app/ with streamlit run main.py."""
from pathlib import Path
import streamlit as st
from release import load
from privacy import InvalidRelease
from navigation import navigate

st.set_page_config(page_title="Meridian · Employee Listening",page_icon=str(Path(__file__).with_name("meridian_brand_logo.png")),layout="wide")
st.html(Path(__file__).with_name("style.css"))
try:
    data = load()
    navigate(data)
except InvalidRelease:
    st.error("This view is unavailable. Restore the reviewed aggregate files or reset the page.")
    if st.button("Reset view"):
        st.session_state.clear()
        st.rerun()
    st.stop()
