import streamlit as st
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON, COURSE_INFO
from utils.style import inject_css
from views import home, team, graph_basic, matrix, linear_algebra, routing

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_SUBTITLE}",
    page_icon=APP_ICON,
    layout="wide"
)

inject_css()

PAGES = {
    "🏠 Home": home.render,
    "👥 Team Member Profile": team.render,
    "📈 Visualisasi Graf Dasar": graph_basic.render,
    "🧮 Adjacency Matrix": matrix.render,
    "🧬 Aljabar Linear": linear_algebra.render,
    "🗺️ City Routing": routing.render,
}

# =========================
# HEADER
# =========================

st.markdown(
    f"""
    <div style="
        text-align:center;
        padding:15px 5px 10px 5px;
    ">
        <div style="font-size:42px;">{APP_ICON}</div>
        <h1 style="margin:0;">{APP_NAME}</h1>
        <p style="margin:5px 0;">{APP_SUBTITLE}</p>
    </div>
    """,
    unsafe_allow_html=True
)

# =========================
# NAVIGATION
# =========================

choice = st.selectbox(
    "📱 Menu",
    list(PAGES.keys()),
    index=0
)

st.divider()

# =========================
# PAGE
# =========================

PAGES[choice]()

# =========================
# FOOTER
# =========================

st.divider()

st.caption(COURSE_INFO)