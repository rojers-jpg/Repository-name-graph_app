import base64
import os
import streamlit as st
from utils.style import section_title

PHOTO_DIR = os.path.join("data", "photos")

MEMBERS = [
    {
        "nama": "Rojer Danuarta S",
        "nim": "004202500002",
        "contribution": "Designed and developed the Home page, including the overall layout and navigation. Built the additional Live HP Tracking feature, which draws route lines between devices and extends routing from R2 to R4. Also integrated the visitor entry flow with automated email notifications.",
    },
    {
        "nama": "Leady Geral",
        "nim": "0000000002",
        "contribution": "Developed the Team Member Profile page, presenting member identities and contributions in a structured layout. Implemented the Vector Operations module, providing interactive calculations and visualizations of core vector concepts.",
    },
    {
        "nama": "Ferdian",
        "nim": "0000000003",
        "contribution": "Built the Geometric Transformations module, implementing matrix-based 2D transformations with interactive input and real-time visual results.",
    },
]


def _photo_path(nim):
    return os.path.join(PHOTO_DIR, f"{nim}.png")


def _to_data_uri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def _placeholder(name):
    initials = "".join(p[0] for p in name.split()[:2]).upper()
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'>"
        f"<rect width='300' height='300' fill='#4338ca'/>"
        f"<text x='50%' y='54%' dominant-baseline='middle' text-anchor='middle' "
        f"fill='white' font-size='110' font-family='sans-serif'>{initials}</text></svg>"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def render():
    st.markdown(
        """
        <style>
        .team-card, .card, .member-card, [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #fce7f3 !important;
            border: 1.5px solid #f9a8d4 !important;
            border-radius: 16px !important;
        }
        .team-card *, .card *, .member-card *, [data-testid="stVerticalBlockBorderWrapper"] * {
            color: #111827 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    section_title("Team Member Profile")
    st.markdown(
        """
        <style>
        .member-card {
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 14px;
            padding: 16px;
            text-align: center;
            margin-bottom: 10px;
            background: rgba(255, 255, 255, 0.85);
        }
        .member-card img {
            width: 140px;
            height: 140px;
            object-fit: cover;
            border-radius: 50%;
            margin-bottom: 10px;
        }
        .member-card .name {
            font-weight: 700;
            font-size: 1.05rem;
        }
        .member-card .nim {
            font-size: 0.9rem;
            opacity: 0.85;
            margin: 4px 0 8px 0;
        }
        .member-card .contrib {
            font-size: 0.85rem;
            text-align: left;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(len(MEMBERS))
    for col, m in zip(cols, MEMBERS):
        nim = m["nim"]
        with col:
            p = _photo_path(nim)
            src = _to_data_uri(p) if os.path.exists(p) else _placeholder(m["nama"])
            st.markdown(
                f"""
                <div class="member-card">
                    <img src="{src}" alt="{m['nama']}" />
                    <div class="name">{m['nama']}</div>
                    <div class="nim">Student Identity: {nim}</div>
                    <div class="contrib"><b>Contribution:</b><br>{m['contribution']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


