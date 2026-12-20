import streamlit as st
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON, COURSE_INFO
from utils.style import inject_css
from views import home, team, vectors, transform

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_SUBTITLE}",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

PAGES = {
    "Home": home.render,
    "Team": team.render,
    "Vectors": vectors.render,
    "Transform": transform.render,
}

page_names = list(PAGES.keys())
current_page = st.session_state.get("current_page", page_names[0])
if current_page not in PAGES:
    current_page = page_names[0]

# Bar navigasi atas agar mudah diakses di HP
cols = st.columns(len(page_names))
for col, name in zip(cols, page_names):
    if col.button(name, use_container_width=True, type="primary" if name == current_page else "secondary"):
        current_page = name
        st.session_state["current_page"] = name
        st.rerun()

with st.sidebar:
    st.markdown(
        f'<div class="brand"><div class="logo">{APP_ICON}</div><div class="name">{APP_NAME}</div></div>',
        unsafe_allow_html=True,
    )
    selected = st.radio(
        "Navigation",
        page_names,
        index=page_names.index(current_page),
        label_visibility="collapsed",
    )
    if selected != current_page:
        current_page = selected
        st.session_state["current_page"] = selected
        st.rerun()
    st.markdown(f'<div class="side-note">{COURSE_INFO}</div>', unsafe_allow_html=True)

PAGES[current_page]()
