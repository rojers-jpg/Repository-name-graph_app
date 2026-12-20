from pathlib import Path
import streamlit as st
from utils.style import section_title

LOGO_PATH = Path("assets/pu_logo.png")


def render():
    st.markdown(
        """
        <style>
        /* Paksa teks paragraf, list, dan kartu di bawah Final Project Overview jadi hitam tegas */
        [data-testid="stAppViewContainer"] .stMarkdown p,
        [data-testid="stAppViewContainer"] .stMarkdown li,
        [data-testid="stAppViewContainer"] .stMarkdown strong,
        [data-testid="stAppViewContainer"] .stMarkdown span,
        [data-testid="stAppViewContainer"] .stMarkdown h2,
        [data-testid="stAppViewContainer"] .stMarkdown h3,
        [data-testid="stAppViewContainer"] .stMarkdown h4,
        [data-testid="stVerticalBlockBorderWrapper"] * {
            color: #111827 !important;
        }
        /* Jaga teks banner hero & tombol menu popover tetap putih */
        [data-testid="stAppViewContainer"] .hero *,
        [data-testid="stAppViewContainer"] [class*="hero"] *,
        [data-testid="stAppViewContainer"] [class*="banner"] *,
        [data-testid="stPopover"] button,
        [data-testid="stPopover"] button * {
            color: #ffffff !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <style>
        /* Hanya pastikan teks Final Project Overview hitam tegas */
        [data-testid="stAppViewContainer"] .overview,
        [data-testid="stAppViewContainer"] .overview *,
        [data-testid="stAppViewContainer"] [class*="overview"],
        [data-testid="stAppViewContainer"] [class*="overview"] * {
            color: #111827 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #7f1d1d 0%, #14532d 65%, #0f172a 100%);
            border: 1px solid rgba(250, 204, 21, 0.45);
            border-radius: 16px;
            padding: 24px 28px;
            color: #fffbeb;
            margin-bottom: 18px;
        ">
            <div style="font-size: 0.85rem; letter-spacing: 0.08em; text-transform: uppercase; color: #fde68a;">
                🎄 Holiday Edition • Linear Algebra Final Project
            </div>
            <h1 style="margin: 6px 0 8px 0; color: #ffffff; font-size: 2rem;">
                Interactive Linear Algebra Web App
            </h1>
            <p style="margin: 0; color: #ecfdf5; font-size: 1rem;">
                Lecturer: <strong>Edwin Setiawan Nugraha</strong>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_logo, col_info = st.columns([1, 2.5])
    with col_logo:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), caption="President University", width="stretch")
        else:
            st.warning("Place the President University logo at `assets/pu_logo.png`.")

    with col_info:
        section_title("Final Project Overview")
        st.markdown(
            """
            - **Course:** Linear Algebra — Final Project
            - **Lecturer:** Edwin Setiawan Nugraha
            - **Institution:** President University
            - **Main Modules:** Vector Operations & Visualization (2D/3D + Cross Product) and Geometric Transformations
            - **Submission Deadline:** January 2, 2027
            """
        )

    c1, c2 = st.columns(2)
    with c1:
        st.info("**Vector Operations**: Enter 2D/3D vector components, compute operations, angles, projections, and 3D cross products.")
    with c2:
        st.success("**Geometric Transformations**: Upload images and inspect transformation parameters, 3x3 matrices, and transformed outputs.")


