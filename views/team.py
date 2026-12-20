import os
import base64
from io import BytesIO
import streamlit as st
from PIL import Image, ImageOps
from utils.style import section_title

PHOTO_DIR = os.path.join("data", "photos")

MEMBERS = [
    {"nama": "Rojer Danuarta S", "nim": "004202500002", "contribution": "Saya akan lawan"},
    {"nama": "Leady Geral", "nim": "0000000002", "contribution": "hidup jokowi"},
    {"nama": "Ferdian", "nim": "0000000003", "contribution": "We walk the talk not only talk the talk"},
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


def _save_square(file, nim):
    os.makedirs(PHOTO_DIR, exist_ok=True)
    img = Image.open(file).convert("RGB")
    img = ImageOps.fit(img, (300, 300), Image.LANCZOS)
    img.save(_photo_path(nim), format="PNG")


def render():
    section_title("Team Member Profile")
    st.markdown(
        "Click **Change Photo** to upload a profile picture. Note: on Streamlit Community Cloud, "
        "uploaded photos can reset on restart — for permanent photos, place `nim.png` in `data/photos/` "
        "and commit it to GitHub."
    )
    st.session_state.setdefault("photo_nonce", {})

    st.markdown(
        """
        <style>
        .member-card {
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 14px;
            padding: 16px;
            text-align: center;
            margin-bottom: 10px;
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
        nonce = st.session_state["photo_nonce"].setdefault(nim, 0)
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
            with st.expander("Change Photo"):
                up = st.file_uploader("Upload PNG/JPG", type=["png", "jpg", "jpeg"], key=f"up_{nim}_{nonce}")
                if up is not None:
                    try:
                        _save_square(up, nim)
                        st.success("Photo updated.")
                        st.session_state["photo_nonce"][nim] += 1
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to process image: {e}")
            if os.path.exists(p):
                if st.button("Remove Photo", key=f"del_{nim}"):
                    os.remove(p)
                    st.rerun()
