"""CSS kustom: background, nama aplikasi, kartu, badge, profil."""
import streamlit as st
from utils.config import THEME

# warna: (background 1, background 2, background 3, warna utama, warna aksen)
THEMES = {
    "aurora": ("#eef2ff", "#ecfeff", "#fdf4ff", "#4338ca", "#06b6d4"),
    "mint":   ("#ecfdf5", "#f0fdfa", "#f7fee7", "#047857", "#14b8a6"),
    "senja":  ("#fff7ed", "#fef2f2", "#fdf4ff", "#c2410c", "#ec4899"),
    "langit": ("#eff6ff", "#f0f9ff", "#f5f3ff", "#1d4ed8", "#38bdf8"),
}


def inject_css():
    b1, b2, b3, PRIMARY, ACCENT = THEMES.get(THEME, THEMES["aurora"])
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] {{ font-family: 'Poppins', sans-serif; }}

        /* ===== BACKGROUND ===== */
        .stApp {{
            background:
                radial-gradient(circle at 12% 8%, {ACCENT}22 0, transparent 38%),
                radial-gradient(circle at 88% 92%, {PRIMARY}1f 0, transparent 40%),
                radial-gradient({PRIMARY}14 1px, transparent 1px),
                linear-gradient(135deg, {b1} 0%, {b2} 50%, {b3} 100%);
            background-size: auto, auto, 24px 24px, auto;
            background-attachment: fixed;
        }}
        [data-testid="stHeader"] {{ background: transparent; }}
        [data-testid="stSidebar"] {{
            background: rgba(255,255,255,.72);
            backdrop-filter: blur(12px);
            border-right: 1px solid {PRIMARY}22;
        }}

        /* ===== NAMA APLIKASI ===== */
        .brand {{ display: flex; align-items: center; gap: .6rem; margin: .2rem 0 1rem 0; }}
        .brand .logo {{
            width: 44px; height: 44px; border-radius: 14px; font-size: 1.5rem;
            display: flex; align-items: center; justify-content: center;
            background: linear-gradient(135deg, {PRIMARY}, {ACCENT});
            box-shadow: 0 6px 16px {PRIMARY}55;
        }}
        .brand .name {{
            font-weight: 800; font-size: 1.45rem; letter-spacing: -.5px;
            background: linear-gradient(90deg, {PRIMARY}, {ACCENT});
            -webkit-background-clip: text; background-clip: text; color: transparent;
        }}
        .side-note {{ color: #6b7280; font-size: .8rem; }}

        /* ===== HERO ===== */
        .hero {{
            position: relative; overflow: hidden;
            background: linear-gradient(135deg, {PRIMARY}, {ACCENT});
            color: white; padding: 2.8rem 2.2rem; border-radius: 24px;
            box-shadow: 0 16px 40px {PRIMARY}44; margin-bottom: 1.6rem;
        }}
        .hero::before {{
            content: ""; position: absolute; right: -60px; top: -60px;
            width: 260px; height: 260px; border-radius: 50%;
            background: rgba(255,255,255,.14);
        }}
        .hero::after {{
            content: ""; position: absolute; right: 90px; bottom: -90px;
            width: 200px; height: 200px; border-radius: 50%;
            background: rgba(255,255,255,.10);
        }}
        .hero .eyebrow {{
            display: inline-block; padding: .2rem .8rem; border-radius: 999px;
            background: rgba(255,255,255,.2); font-size: .8rem; font-weight: 500; margin-bottom: .8rem;
        }}
        .hero h1 {{
            margin: 0 0 .3rem 0; font-size: 3rem; font-weight: 800;
            letter-spacing: -1.5px; color: white; position: relative;
        }}
        .hero h2 {{
            margin: 0 0 .8rem 0; font-size: 1.15rem; font-weight: 500; color: rgba(255,255,255,.95);
            position: relative; padding: 0;
        }}
        .hero p {{ margin: 0; opacity: .9; font-size: 1rem; max-width: 720px; position: relative; }}

        /* ===== KARTU, BADGE, PROFIL ===== */
        .card {{
            background: rgba(255,255,255,.92); border-radius: 18px; padding: 1.2rem 1.3rem;
            box-shadow: 0 6px 22px rgba(31,41,55,.08); border: 1px solid {PRIMARY}1a;
            height: 100%; color: #1f2937; transition: transform .2s, box-shadow .2s;
        }}
        .card:hover {{ transform: translateY(-3px); box-shadow: 0 12px 28px {PRIMARY}33; }}
        .card h4 {{ margin: 0 0 .5rem 0; color: {PRIMARY}; }}
        .card p, .card li {{ color: #374151; font-size: .95rem; }}

        .badge {{
            display: inline-block; padding: .25rem .7rem; margin: .15rem .15rem;
            border-radius: 999px; background: {PRIMARY}14; color: {PRIMARY};
            font-size: .82rem; font-weight: 500; border: 1px solid {PRIMARY}33;
        }}

        .profile {{ text-align: center; }}
        .profile img {{
            width: 150px; height: 150px; border-radius: 50%; object-fit: cover;
            border: 4px solid {ACCENT}; box-shadow: 0 6px 18px rgba(0,0,0,.18);
        }}
        .profile .name {{ font-weight: 600; font-size: 1.1rem; margin-top: .7rem; color: #111827; }}
        .profile .nim  {{ color: {PRIMARY}; font-weight: 500; font-size: .9rem; }}
        .profile .contrib {{ color: #4b5563; font-size: .9rem; margin-top: .5rem; }}

        .section-title {{
            border-left: 6px solid {ACCENT}; padding-left: .7rem;
            font-weight: 700; font-size: 1.4rem; margin: 1.2rem 0 .8rem 0; color: #111827;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def card(title: str, body_html: str):
    st.markdown(f'<div class="card"><h4>{title}</h4>{body_html}</div>', unsafe_allow_html=True)


def section_title(text: str):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)
