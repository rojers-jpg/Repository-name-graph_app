from utils.visitor_alert import send_visitor_email
import streamlit as st
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON, COURSE_INFO
from utils.style import inject_css
from views import home, team, vectors, transform, live_routing

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_SUBTITLE}",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_css()

st.markdown(
    """
    <style>
    /* 1. Kartu profil tim tetap pink lembut dengan font hitam */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stAppViewContainer"] .team-card,
    [data-testid="stAppViewContainer"] .card {
        background-color: #fce7f3 !important;
        border: 1.5px solid #f9a8d4 !important;
        border-radius: 16px !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] *,
    [data-testid="stAppViewContainer"] .team-card *,
    [data-testid="stAppViewContainer"] .card * {
        color: #111827 !important;
    }

    /* 2. Tombol ☰ Menu (popover) background gelap -> teks putih */
    [data-testid="stPopover"] button,
    [data-testid="stPopover"] button * {
        background-color: #1f2937 !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }

    /* 3. Banner utama (hero) background gradasi gelap -> teks putih */
    [data-testid="stAppViewContainer"] .hero,
    [data-testid="stAppViewContainer"] .hero *,
    [data-testid="stAppViewContainer"] [class*="hero"],
    [data-testid="stAppViewContainer"] [class*="hero"] *,
    [data-testid="stAppViewContainer"] [class*="banner"],
    [data-testid="stAppViewContainer"] [class*="banner"] * {
        color: #ffffff !important;
    }

    /* 4. Ikon buka sidebar (>>) di pojok kiri atas tetap hitam */
    /* Pastikan teks Final Project Overview & isi kartu di Home jelas (hitam tegas) */
    [data-testid="stAppViewContainer"] .overview,
    [data-testid="stAppViewContainer"] .overview *,
    [data-testid="stAppViewContainer"] [class*="overview"],
    [data-testid="stAppViewContainer"] [class*="overview"] *,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3 {
        color: #111827 !important;
    }

    [data-testid="collapsedControl"],
    /* Pastikan teks Final Project Overview & isi kartu di Home jelas (hitam tegas) */
    [data-testid="stAppViewContainer"] .overview,
    [data-testid="stAppViewContainer"] .overview *,
    [data-testid="stAppViewContainer"] [class*="overview"],
    [data-testid="stAppViewContainer"] [class*="overview"] *,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3 {
        color: #111827 !important;
    }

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
    "Live HP Routing (R2-R4)": live_routing.render,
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

send_visitor_email()
PAGES[current_page]()




