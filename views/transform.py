"""Menu Geometric Transformations: transformasi gambar dengan matriks."""
import io
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageOps
from utils.style import section_title

MAX_SIDE = 500
MAX_OUT = 1400


def _sample_image():
    W, H = 480, 320
    img = Image.new("RGB", (W, H), "#eef2ff")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill="#c7d2fe")
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill="#c7d2fe")
    d.line([(W / 2, 0), (W / 2, H)], fill="#6b7280", width=2)
    d.line([(0, H / 2), (W, H / 2)], fill="#6b7280", width=2)
    f = [(90, 60), (210, 60), (210, 90), (125, 90), (125, 130), (190, 130),
         (190, 160), (125, 160), (125, 260), (90, 260)]
    d.polygon(f, fill="#4338ca")
    d.ellipse([300, 50, 400, 150], fill="#e11d48")
    d.polygon([(300, 270), (420, 270), (300, 180)], fill="#06b6d4")
    d.rectangle([0, 0, W - 1, H - 1], outline="#4338ca", width=3)
    d.text((14, 8), "Contoh gambar", fill="#1f2937")
    return img


def _load(file):
    img = ImageOps.exif_transpose(Image.open(file))
    if img.mode in ("RGBA", "LA", "P"):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        bg.alpha_composite(rgba)
        img = bg
    img = img.convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    return img


def build_matrix(kind, p):
    if kind == "Rotation":
        t = np.radians(p["angle"])
        c, s = np.cos(t), np.sin(t)
        return np.array([[c, -s, 0.0], [s, c, 0.0], [0, 0, 1.0]])
    if kind == "Scaling":
        return np.array([[p["sx"], 0.0, 0.0], [0.0, p["sy"], 0.0], [0, 0, 1.0]])
    if kind == "Reflection":
        m = {
            "Terhadap sumbu-x": [[1, 0], [0, -1]],
            "Terhadap sumbu-y": [[-1, 0], [0, 1]],
            "Terhadap garis y = x": [[0, 1], [1, 0]],
            "Terhadap garis y = -x": [[0, -1], [-1, 0]],
        }[p["axis"]]
        M = np.eye(3)
        M[:2, :2] = np.array(m, float)
        return M
    if kind == "Shearing":
        return np.array([[1.0, p["kx"], 0.0], [p["ky"], 1.0, 0.0], [0, 0, 1.0]])
    return np.array([[1.0, 0.0, p["tx"]], [0.0, 1.0, p["ty"]], [0, 0, 1.0]])


def transform_image(img, M, bg_rgb):
    W, H = img.size
    cx, cy = W / 2, H / 2
    corners = np.array([[-cx, cy, 1], [cx, cy, 1], [cx, -cy, 1], [-cx, -cy, 1]], float).T
    tc = M @ corners
    xs = np.concatenate([corners[0], tc[0]])
    ys = np.concatenate([corners[1], tc[1]])
    xmin, xmax, ymin, ymax = xs.min(), xs.max(), ys.min(), ys.max()
    ps = max(1.0, max(xmax - xmin, ymax - ymin) / MAX_OUT)
    out_w, out_h = int(np.ceil((xmax - xmin) / ps)), int(np.ceil((ymax - ymin) / ps))

    P_in = np.array([[1, 0, -cx], [0, -1, cy], [0, 0, 1.0]])
    P_out = np.array([[ps, 0, xmin], [0, -ps, ymax], [0, 0, 1.0]])
    inv = np.linalg.inv(P_in) @ np.linalg.inv(M) @ P_out
    a, b, c = inv[0]
    d, e, f = inv[1]

    moved = img.convert("RGBA").transform(
        (out_w, out_h), Image.Transform.AFFINE, (a, b, c, d, e, f),
        resample=Image.Resampling.BICUBIC, fillcolor=(0, 0, 0, 0)
    )
    canvas = Image.new("RGBA", (out_w, out_h), tuple(bg_rgb) + (255,))
    canvas.alpha_composite(moved)

    draw = ImageDraw.Draw(canvas)
    frame = [((x - xmin) / ps, (ymax - y) / ps) for x, y in [(-cx, cy), (cx, cy), (cx, -cy), (-cx, -cy)]]
    draw.line(frame + [frame[0]], fill=(107, 114, 128, 255), width=2)
    return canvas.convert("RGB")


def _png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def render():
    section_title("Geometric Transformations")
    st.markdown("Unggah gambar, pilih transformasi, lalu lihat gambar asli, parameter, matriks, dan hasil.")

    up = st.file_uploader("Unggah gambar (PNG / JPG)", type=["png", "jpg", "jpeg"])
    if up is not None:
        try:
            img = _load(up)
        except Exception as e:
            st.error(f"Gambar tidak dapat dibaca: {e}")
            return
    else:
        img = _sample_image()
        st.info("Menggunakan gambar contoh.")

    kind = st.radio(
        "Pilih transformasi",
        ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"],
        horizontal=True,
    )

    p = {}
    c1, c2 = st.columns([1.2, 1])
    with c1:
        if kind == "Rotation":
            p["angle"] = st.slider("Sudut rotasi (derajat)", -180, 180, 45)
        elif kind == "Scaling":
            p["sx"] = st.slider("Skala X (sx)", 0.1, 3.0, 1.5, 0.1)
            p["sy"] = st.slider("Skala Y (sy)", 0.1, 3.0, 0.7, 0.1)
        elif kind == "Reflection":
            p["axis"] = st.radio(
                "Cerminkan",
                ["Terhadap sumbu-x", "Terhadap sumbu-y", "Terhadap garis y = x", "Terhadap garis y = -x"],
            )
        elif kind == "Shearing":
            p["kx"] = st.slider("Shear X (kx)", -1.0, 1.0, 0.5, 0.05)
            p["ky"] = st.slider("Shear Y (ky)", -1.0, 1.0, 0.0, 0.05)
        else:
            p["tx"] = st.slider("Translasi X (tx)", -200, 200, 50)
            p["ty"] = st.slider("Translasi Y (ty)", -200, 200, -30)

        bg_hex = st.color_picker("Warna latar hasil", "#ffffff")
        bg_rgb = tuple(int(bg_hex.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))

    with c2:
        M = build_matrix(kind, p)
        st.markdown("**Matriks Transformasi (3x3)**")
        st.dataframe(pd.DataFrame(np.round(M, 4)), width="stretch")
        st.markdown("**Parameter**")
        st.json(p)

    out_img = transform_image(img, M, bg_rgb)
    col_orig, col_res = st.columns(2)
    with col_orig:
        st.markdown("**Gambar Asli**")
        st.image(img, width="stretch")
    with col_res:
        st.markdown("**Gambar Hasil**")
        st.image(out_img, width="stretch")
        st.download_button(
            "Unduh Hasil (PNG)",
            data=_png_bytes(out_img),
            file_name=f"transform_{kind.lower()}.png",
            mime="image/png",
        )
