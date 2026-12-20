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

# Override warna: kartu pink + font hitam + ikon menu hitam (title tidak diubah)
st.markdown(
    """
    <style>
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stAppViewContainer"] .team-card,
    [data-testid="stAppViewContainer"] .card {
        background-color: #fce7f3 !important;
        border: 1.5px solid #f9a8d4 !important;
        border-radius: 16px !important;
    }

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

col_menu, col_group = st.columns([1, 3])
with col_menu:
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

with col_group:
    st.markdown(
        '<div style="text-align:right; font-weight:700; font-size:0.95rem; padding-top:0.45rem; color:#111827;">Grup 4 &bull; Class 4</div>',
        unsafe_allow_html=True,
    )

with st.sidebar:
    st.markdown(
        f'<div class="brand"><div class="logo">{APP_ICON}</div><div class="name">{APP_NAME}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="font-weight:700; margin-bottom:0.5rem; color:#111827;">Grup 4 • Class 4</div>',
        unsafe_allow_html=True,
    )
    selected = st.radio(
        "Navigation",
        page_names,
        index=page_names.index(current_page),
        label_visibility="collapsed",
    )
    if selected != current_page:
        st.session_state["current_page"] = selected
        st.rerun()
    st.markdown(f'<div class="side-note">{COURSE_INFO}</div>', unsafe_allow_html=True)

PAGES[current_page]()
