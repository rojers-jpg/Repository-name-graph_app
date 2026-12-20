import base64
import os
import streamlit as st
from PIL import Image, ImageOps
from utils.style import section_title

PHOTO_DIR = os.path.join("data", "photos")
os.makedirs(PHOTO_DIR, exist_ok=True)

MEMBERS = [
    {"nama": "Rojer danuarta s", "Student Identity": "004202500002", "contribution": "Saya akan lawan"},
    {"nama": "Leady geral", "Student Identity": "0000000002", "contribution": "hidup jokowi"},
    {"nama": "Ferdian", "Student Identity": "0000000003", "contribution": "We walk the talk not only talk the talk"},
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


def _photo_path(Student Identity):
    return os.path.join(PHOTO_DIR, f"{Student Identity}.png")


def _to_data_uri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def _save_square(file, Student Identity):
    img = Image.open(file).convert("RGB")
    img = ImageOps.fit(img, (300, 300), Image.LANCZOS)
    img.save(_photo_path(Student Identity), format="PNG")


def render():
    section_title("👥 Team Member Profile")
    st.caption(
        "Klik **Ganti Foto** untuk mengunggah foto. Catatan: di Streamlit Community Cloud foto hasil unggah "
        "bisa hilang saat aplikasi restart — untuk foto permanen, taruh file `Student Identity.png` di folder `data/photos/` "
        "lalu commit ke GitHub."
    )

    st.session_state.setdefault("photo_nonce", {})
    cols = st.columns(len(MEMBERS))
    for col, m in zip(cols, MEMBERS):
        Student Identity = m["Student Identity"]
        nonce = st.session_state["photo_nonce"].setdefault(Student Identity, 0)
        with col:
            src = _to_data_uri(_photo_path(Student Identity)) if os.path.exists(_photo_path(Student Identity)) else _placeholder(m["nama"])
            st.markdown(
                f"""
                <div class="card profile">
                    <img src="{src}">
                    <div class="name">{m['nama']}</div>
                    <div class="Student Identity">Student Identity: {Student Identity}</div>
                    <div class="contrib"><b>Contribution:</b><br>{m['contribution']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            up = st.file_uploader("Ganti Foto", type=["jpg", "jpeg", "png"],
                                  key=f"up_{Student Identity}_{nonce}", label_visibility="collapsed")
            if up is not None:
                try:
                    _save_square(up, Student Identity)
                    st.success("Foto diperbarui.")
                    st.session_state["photo_nonce"][Student Identity] += 1
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses gambar: {e}")
            if os.path.exists(_photo_path(Student Identity)):
                if st.button("Hapus Foto", key=f"del_{Student Identity}"):
                    os.remove(_photo_path(Student Identity))
                    st.rerun()


