import streamlit as st
from utils.style import card, section_title
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON

OBJECTIVES = [
    "Develop a comprehensive graph theory visualization and analysis tool",
    "Create an interactive matrix application with adjacency matrix features",
    "Build a Java city routing system with Dijkstra's algorithm",
    "Deploy a fully functional web application using Streamlit",
    "Document the entire development process and results",
]

TECH = {
    "Frontend": ["Streamlit", "Folium", "Matplotlib"],
    "Backend": ["Python", "NetworkX", "NumPy", "Pandas"],
    "Algorithms": ["Dijkstra's Algorithm", "Graph Theory"],
    "Deployment": ["GitHub", "Streamlit Community Cloud"],
    "Design": ["Custom CSS", "Google Fonts"],
}


def render():
    st.markdown(
        f"""
        <div class="hero">
            <span class="eyebrow">{APP_ICON} Proyek Akhir • Teori Graf</span>
            <h1>{APP_NAME}</h1>
            <h2>{APP_SUBTITLE}</h2>
            <p>Visualisasi graf, adjacency matrix interaktif, dan pencarian rute terpendek
            dengan algoritma Dijkstra di jaringan kota-kota dunia, lengkap dengan peta 2D dan globe 3D.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    section_title("🎯 Project Objectives")
    cols = st.columns(2)
    for i, obj in enumerate(OBJECTIVES):
        with cols[i % 2]:
            card(f"Objective {i + 1}", f"<p>{obj}</p>")
            st.write("")

    section_title("🛠️ Technologies Used")
    cols = st.columns(len(TECH))
    for col, (cat, items) in zip(cols, TECH.items()):
        with col:
            badges = "".join(f'<span class="badge">{t}</span>' for t in items)
            card(cat, badges)
