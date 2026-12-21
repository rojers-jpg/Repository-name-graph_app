"""CSS kustom: Pink Christmas Theme."""
import streamlit as st
from utils.config import THEME

# Pink Christmas
THEMES = {
    "aurora": ("#fff1f7", "#fff8fb", "#ffe4ef", "#ec4899", "#e11d48"),
    "mint":   ("#fff1f7", "#fff8fb", "#ffe4ef", "#ec4899", "#e11d48"),
    "senja":  ("#fff1f7", "#fff8fb", "#ffe4ef", "#ec4899", "#e11d48"),
    "langit": ("#fff1f7", "#fff8fb", "#ffe4ef", "#ec4899", "#e11d48"),
}


def inject_css():
    b1, b2, b3, PRIMARY, ACCENT = THEMES.get(THEME, THEMES["aurora"])

    st.markdown(
        f"""
        <style>

        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Poppins', sans-serif;
        }}

        /* ===== PINK CHRISTMAS BACKGROUND ===== */

        .stApp {{
            background:
                radial-gradient(circle at 10% 10%, #ffffff 0, transparent 25%),
                radial-gradient(circle at 90% 15%, #fecdd3 0, transparent 25%),
                radial-gradient(circle at 15% 90%, #fbcfe8 0, transparent 30%),
                linear-gradient(135deg, {b1} 0%, {b2} 50%, {b3} 100%);
            background-attachment: fixed;
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        [data-testid="stSidebar"] {{
            background: rgba(255,255,255,.82);
            backdrop-filter: blur(15px);
            border-right: 2px solid #fbcfe8;
        }}

        /* ===== CHRISTMAS LIGHTS ===== */

        .christmas-lights {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 10px;
            z-index: 9999;
            background:
                radial-gradient(circle, #ec4899 0 5px, transparent 6px) 0 0 / 45px 10px,
                radial-gradient(circle, #e11d48 0 5px, transparent 6px) 22px 0 / 45px 10px,
                radial-gradient(circle, #16a34a 0 5px, transparent 6px) 11px 0 / 45px 10px;
            animation: lights 1.5s infinite alternate;
        }}

        @keyframes lights {{
            from {{
                opacity: .55;
            }}
            to {{
                opacity: 1;
            }}
        }}

        /* ===== CHRISTMAS DECORATION ===== */

        .christmas-decoration {{
            text-align: center;
            font-size: 1.8rem;
            margin: -10px 0 15px 0;
            letter-spacing: 8px;
            animation: christmasFloat 3s ease-in-out infinite;
        }}

        @keyframes christmasFloat {{
            0%, 100% {{
                transform: translateY(0);
            }}
            50% {{
                transform: translateY(-4px);
            }}
        }}

        /* ===== NAMA APLIKASI ===== */

        .brand {{
            display: flex;
            align-items: center;
            gap: .6rem;
            margin: .2rem 0 1rem 0;
        }}

        .brand .logo {{
            width: 44px;
            height: 44px;
            border-radius: 14px;
            font-size: 1.5rem;
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #ec4899, #e11d48);
            box-shadow: 0 6px 18px #ec489955;
        }}

        .brand .name {{
            font-weight: 800;
            font-size: 1.45rem;
            letter-spacing: -.5px;
            background: linear-gradient(90deg, #ec4899, #e11d48);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }}

        .side-note {{
            color: #9f1239;
            font-size: .8rem;
        }}

        /* ===== HERO ===== */

        .hero {{
            position: relative;
            overflow: hidden;
            background: linear-gradient(135deg, #ec4899, #e11d48);
            color: white;
            padding: 2.8rem 2.2rem;
            border-radius: 24px;
            box-shadow: 0 16px 40px #ec489944;
            margin-bottom: 1.6rem;
        }}

        .hero::before {{
            content: "🎄";
            position: absolute;
            right: 25px;
            top: 15px;
            font-size: 5rem;
            opacity: .25;
        }}

        .hero::after {{
            content: "❄️";
            position: absolute;
            right: 130px;
            bottom: 20px;
            font-size: 3rem;
            opacity: .3;
        }}

        .hero .eyebrow {{
            display: inline-block;
            padding: .2rem .8rem;
            border-radius: 999px;
            background: rgba(255,255,255,.2);
            font-size: .8rem;
            font-weight: 500;
            margin-bottom: .8rem;
        }}

        .hero h1 {{
            margin: 0 0 .3rem 0;
            font-size: 3rem;
            font-weight: 800;
            letter-spacing: -1.5px;
            color: white;
            position: relative;
        }}

        .hero h2 {{
            margin: 0 0 .8rem 0;
            font-size: 1.15rem;
            font-weight: 500;
            color: rgba(255,255,255,.95);
            position: relative;
        }}

        .hero p {{
            margin: 0;
            opacity: .9;
            font-size: 1rem;
            max-width: 720px;
            position: relative;
        }}

        /* ===== CARD ===== */

        .card {{
            background: rgba(255,255,255,.94);
            border-radius: 18px;
            padding: 1.2rem 1.3rem;
            box-shadow: 0 6px 22px rgba(236,72,153,.12);
            border: 1px solid #fbcfe8;
            height: 100%;
            color: #1f2937;
            transition: transform .2s, box-shadow .2s;
        }}

        .card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 12px 30px rgba(236,72,153,.25);
        }}

        .card h4 {{
            margin: 0 0 .5rem 0;
            color: #db2777;
        }}

        .card p,
        .card li {{
            color: #374151;
            font-size: .95rem;
        }}

        /* ===== BADGE ===== */

        .badge {{
            display: inline-block;
            padding: .25rem .7rem;
            margin: .15rem .15rem;
            border-radius: 999px;
            background: #fce7f3;
            color: #be185d;
            font-size: .82rem;
            font-weight: 500;
            border: 1px solid #f9a8d4;
        }}

        /* ===== PROFILE ===== */

        .profile {{
            text-align: center;
        }}

        .profile img {{
            width: 150px;
            height: 150px;
            border-radius: 50%;
            object-fit: cover;
            border: 4px solid #ec4899;
            box-shadow: 0 6px 20px rgba(236,72,153,.25);
        }}

        .profile .name {{
            font-weight: 600;
            font-size: 1.1rem;
            margin-top: .7rem;
            color: #111827;
        }}

        .profile .nim {{
            color: #db2777;
            font-weight: 500;
            font-size: .9rem;
        }}

        .profile .contrib {{
            color: #4b5563;
            font-size: .9rem;
            margin-top: .5rem;
        }}

        /* ===== SECTION TITLE ===== */

        .section-title {{
            border-left: 6px solid #e11d48;
            padding-left: .7rem;
            font-weight: 700;
            font-size: 1.4rem;
            margin: 1.2rem 0 .8rem 0;
            color: #9f1239;
        }}

        /* ===== STREAMLIT BUTTON ===== */

        .stButton > button {{
            background: linear-gradient(135deg, #ec4899, #e11d48);
            color: white;
            border: none;
            border-radius: 12px;
            font-weight: 600;
            transition: .2s;
        }}

        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 18px rgba(236,72,153,.3);
        }}

        /* ===== CHRISTMAS SNOW ===== */

        .snow {{
            position: fixed;
            top: -20px;
            left: 0;
            width: 100%;
            pointer-events: none;
            z-index: 9998;
            font-size: 18px;
            animation: snowfall 12s linear infinite;
            opacity: .65;
        }}

        @keyframes snowfall {{
            from {{
                transform: translateY(-20px);
            }}
            to {{
                transform: translateY(100vh);
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="christmas-lights"></div>

        <div class="christmas-decoration">
            🎄 ✨ 🎀 ❄️ 🎁 ❄️ 🎀 ✨ 🎄
        </div>

        <div class="snow">
            ❄️　　❄️　　 ❄️　　❄️　　 ❄️　　 ❄️
        </div>
        """,
        unsafe_allow_html=True,
    )


def card(title: str, body_html: str):
    st.markdown(
        f'<div class="card"><h4>{title}</h4>{body_html}</div>',
        unsafe_allow_html=True
    )


def section_title(text: str):
    st.markdown(
        f'<div class="section-title">{text}</div>',
        unsafe_allow_html=True
    )

def _fix_mobile_contrast():
    import streamlit as st
    st.markdown(
        """
        <style>
        /* Paksa teks di dalam kartu / konten utama jadi gelap dan terbaca */
        [data-testid="stAppViewContainer"] .stMarkdown,
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] h4,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] span,
        [data-testid="stAppViewContainer"] div {
            color: #1f2937;
        }
        /* Paksa ikon buka sidebar (>>) di pojok kiri atas kelihatan jelas */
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
