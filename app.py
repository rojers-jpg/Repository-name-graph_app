import streamlit as st
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON, COURSE_INFO
from utils.style import inject_css
from views import home, team, vectors, transform

st.set_page_config(page_title=f"{APP_NAME} | {APP_SUBTITLE}", page_icon=APP_ICON, layout="wide")
inject_css()

PAGES = {
    "🏠 Home": home.render,
    "👥 Team Member Profile": team.render,
    "➕ Vector Operations": vectors.render,
    "🖼️ Geometric Transformations": transform.render,
}

with st.sidebar:
    st.markdown(
        f'<div class="brand"><div class="logo">{APP_ICON}</div><div class="name">{APP_NAME}</div></div>',
        unsafe_allow_html=True,
    )
    choice = st.radio("Navigation", list(PAGES.keys()), label_visibility="collapsed")
    st.markdown(f'<div class="side-note">{COURSE_INFO}</div>', unsafe_allow_html=True)

PAGES[choice]()
