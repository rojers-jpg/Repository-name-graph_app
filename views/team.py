import base64
import os
import streamlit as st
from utils.style import section_title

PHOTO_DIR = os.path.join("data", "photos")

MEMBERS = [
    {
        "nama": "Rojer Danuarta S",
        "nim": "004202500002",
        "contribution": "Designed and developed the Home page, including the overall layout and navigation. Built the additional Live HP Tracking feature, which draws route lines between devices and extends shortest-path routing from R2 to R4 (Dijkstra algorithm). Also integrated the visitor entry flow with automated email notifications.",
    },
    {
        "nama": "Leady Geraldine Simanjuntak",
        "nim": "004202500024",
        "contribution": "Developed the Team Member Profile page, presenting member identities and contributions in a structured layout. Implemented the Vector Operations module, providing interactive calculations and visualizations of core vector concepts.",
    },
    {
        "nama": "Andre Ferdiansyah",
        "nim": "004202500023",
        "contribution": "Built the Geometric Transformations module, implementing matrix-based 2D transformations with interactive input and real-time visual results.",
    },
]


def _placeholder(name: str) -> str:
    initials = "".join(w[0] for w in name.split()[:2]).upper() or "?"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">'
        f'<rect width="200" height="200" fill="#4338ca"/>'
        f'<text x="50%" y="54%" font-family="Arial" font-size="80" fill="white" '
        f'text-anchor="middle" dominant-baseline="middle">{initials}</text></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _photo_path(nim):
    return os.path.join(PHOTO_DIR, f"{nim}.png")


def _to_data_uri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def render():
    section_title("Team Member Profile")

    cols = st.columns(len(MEMBERS))
    for col, m in zip(cols, MEMBERS):
        nim = m["nim"]
        photo_file = _photo_path(nim)
        with col:
            src = _to_data_uri(photo_file) if os.path.exists(photo_file) else _placeholder(m["nama"])
            st.markdown(
                f"""
                <div class="card profile">
                    <img src="{src}">
                    <div class="name">{m['nama']}</div>
                    <div class="nim">Student Identity: {nim}</div>
                    <div class="contrib"><b>Contribution:</b><br>{m['contribution']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )