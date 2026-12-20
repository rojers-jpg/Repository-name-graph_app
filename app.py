import streamlit as st
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON, COURSE_INFO
from utils.style import inject_css
from views import home, team, vectors, transform

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_SUBTITLE}",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_css()

# Override tema: kartu pink + font hitam + ikon menu hitam agar jelas di HP
st.markdown(
    """
    <style>
    /* Kartu profil / konten jadi pink lembut dengan border pink */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stAppViewContainer"] .team-card,
    [data-testid="stAppViewContainer"] .card {
        background-color: #fce7f3 !important;
        border: 1.5px solid #f9a8d4 !important;
        border-radius: 16px !important;
    }

    /* Semua tulisan nama, Student Identity, dan Contribution jadi hitam tegas */
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h4,
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] span,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] div {
        color: #111827 !important;
    }

    /* Ikon buka sidebar (>>) di pojok kiri atas & tombol header jadi hitam */
    [data-testid="collapsedControl"],
    [data-testid="collapsedControl"] svg,
    header button,
    header svg {
        color: #111827 !important;
        fill: #111827 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PAGES = {
    "Home": home.render,
    "Team Member Profile": team.render,
    "Vector Operations": vectors.render,
    "Geometric Transformations": transform.render,
}

page_names = list(PAGES.keys())
current_page = st.session_state.get("current_page", page_names[0])
if current_page not in PAGES:
    current_page = page_names[0]

# Menu garis 3 (dropdown) di bagian atas supaya rapi di HP
with st.popover("☰ Menu"):
    for name in page_names:
        if st.button(
            name,
            key=f"nav_{name}",
            use_container_width=True,
            type="primary" if name == current_page else "secondary",
        ):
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
