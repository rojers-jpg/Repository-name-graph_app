import heapq
import math
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from streamlit_js_eval import get_geolocation

@st.cache_resource
def get_live_devices():
    return {}  # format: {nama_hp: {"lat": float, "lon": float}}

def haversine_meters(lat1, lon1, lat2, lon2):
    R = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def latlon_to_xy_meters(lat, lon, ref_lat, ref_lon):
    R = 6371000.0
    x = math.radians(lon - ref_lon) * R * math.cos(math.radians(ref_lat))
    y = math.radians(lat - ref_lat) * R
    return np.array([x, y], dtype=float)

def dijkstra_distance(graph, start, end):
    queue = [(0.0, start, [start])]
    visited = set()
    while queue:
        dist, node, path = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)
        if node == end:
            return dist, path
        for neighbor, weight in graph.get(node, {}).items():
            if neighbor not in visited:
                heapq.heappush(queue, (dist + weight, neighbor, path + [neighbor]))
    return float("inf"), []

def render():
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] label {
            color: #111827 !important;
        }
        [data-testid="stPopover"] button,
        [data-testid="stPopover"] button * {
            background-color: #1f2937 !important;
            color: #ffffff !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #fce7f3 !important;
            border: 1.5px solid #f9a8d4 !important;
            border-radius: 16px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("🗺️ Live HP Tracking — Google Maps (R² → R⁴)")
    st.write(
        "Melacak posisi HP secara real-time langsung di tampilan **Google Maps** "
        "dengan perhitungan vektor linear dan Dijkstra."
    )

    devices = get_live_devices()

    with st.container(border=True):
        st.subheader("1. Hubungkan HP Kamu")
        nama = st.text_input("Nama HP / Teman", placeholder="Contoh: Rojer")
        loc = get_geolocation()

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("📍 Update GPS Real-Time", type="primary", use_container_width=True):
                if not nama.strip():
                    st.warning("Isi nama HP dulu.")
                elif len(devices) >= 4 and nama.strip() not in devices:
                    st.error("Maksimal hanya 4 HP (Ruang R⁴).")
                elif loc and "coords" in loc:
                    devices[nama.strip()] = {
                        "lat": loc["coords"]["latitude"],
                        "lon": loc["coords"]["longitude"],
                    }
                    st.success(f"Lokasi **{nama.strip()}** terhubung!")
                    st.rerun()
                else:
                    st.warning("Izinkan akses lokasi (GPS) di browser HP lalu coba lagi.")
        with col_b:
            if st.button("🔄 Refresh Peta", use_container_width=True):
                st.rerun()

        if st.button("🗑️ Reset Semua HP"):
            devices.clear()
            st.rerun()

    names = list(devices.keys())
    n = len(names)

    st.subheader(f"2. Peta Google Maps Real-Time ({n}/4 HP Aktif)")
    if n == 0:
        st.info("Belum ada HP yang terhubung. Tekan **Update GPS Real-Time** untuk memunculkan Google Maps.")
        return

    # Tampilkan Google Maps embed di posisi HP terbaru / pertama
    mode_peta = st.radio(
        "Tampilan Google Maps",
        ["Peta Jalan (Default)", "Satelit"],
        horizontal=True,
    )
    t_param = "m" if mode_peta == "Peta Jalan (Default)" else "k"

    if n == 1:
        lat0, lon0 = devices[names[0]]["lat"], devices[names[0]]["lon"]
        gmap_embed_url = f"https://maps.google.com/maps?q={lat0},{lon0}&t={t_param}&z=16&ie=UTF8&iwloc=&output=embed"
        components.iframe(gmap_embed_url, height=380)
        st.link_button("Buka Lokasi di Google Maps", f"https://www.google.com/maps?q={lat0},{lon0}")
        st.info("Minimal **2 HP** harus terhubung untuk menghitung vektor selisih, interpolasi linear, dan Dijkstra.")
        return

    # Jika >= 2 HP: pilih HP asal & tujuan
    ref_lat, ref_lon = devices[names[0]]["lat"], devices[names[0]]["lon"]
    pos_vectors = {
        name: latlon_to_xy_meters(devices[name]["lat"], devices[name]["lon"], ref_lat, ref_lon)
        for name in names
    }

    graph = {name: {} for name in names}
    for i in range(n):
        for j in range(i + 1, n):
            a, b = names[i], names[j]
            d = haversine_meters(
                devices[a]["lat"], devices[a]["lon"],
                devices[b]["lat"], devices[b]["lon"],
            )
            graph[a][b] = d
            graph[b][a] = d

    with st.container(border=True):
        st.subheader(f"3. Analisis Vektor Linear & Rute (Ruang R^{n})")
        c1, c2 = st.columns(2)
        with c1:
            start = st.selectbox("Dari HP (P₁)", names, index=0)
        with c2:
            end = st.selectbox("Ke HP (P₂)", names, index=n - 1)

        t_val = st.slider("Parameter Interpolasi Linear (t)", 0.0, 1.0, 0.5, 0.05)

        if start != end:
            s_lat, s_lon = devices[start]["lat"], devices[start]["lon"]
            e_lat, e_lon = devices[end]["lat"], devices[end]["lon"]
            interp_lat = s_lat + t_val * (e_lat - s_lat)
            interp_lon = s_lon + t_val * (e_lon - s_lon)

            # Embed Google Maps langsung di titik interpolasi P(t) atau rute P1 -> P2
            gmap_embed_url = (
                f"https://maps.google.com/maps?saddr={s_lat},{s_lon}&daddr={e_lat},{e_lon}"
                f"&t={t_param}&z=15&output=embed"
            )
            components.iframe(gmap_embed_url, height=400)

            b1, b2 = st.columns(2)
            with b1:
                st.link_button(
                    "🚀 Buka Rute di Google Maps",
                    f"https://www.google.com/maps/dir/?api=1&origin={s_lat},{s_lon}&destination={e_lat},{e_lon}",
                    use_container_width=True,
                )
            with b2:
                st.link_button(
                    f"📍 Titik Tengah P(t={t_val:.2f})",
                    f"https://www.google.com/maps?q={interp_lat},{interp_lon}",
                    use_container_width=True,
                )

            p1, p2 = pos_vectors[start], pos_vectors[end]
            diff = p2 - p1
            p_interp = p1 + t_val * diff

            st.latex(
                rf"\Delta \mathbf{{v}} = \mathbf{{P}}_2 - \mathbf{{P}}_1 = "
                rf"\begin{{bmatrix}} {diff[0]:.1f} \\ {diff[1]:.1f} \end{{bmatrix}} \text{{ m}}, \quad "
                rf"\|\Delta \mathbf{{v}}\|_2 = {np.linalg.norm(diff):.1f} \text{{ m}}"
            )
            st.latex(
                rf"\mathbf{{P}}(t={t_val:.2f}) = \mathbf{{P}}_1 + t(\mathbf{{P}}_2 - \mathbf{{P}}_1) = "
                rf"\begin{{bmatrix}} {p_interp[0]:.1f} \\ {p_interp[1]:.1f} \end{{bmatrix}} \text{{ m}}"
            )

            if st.button("Hitung Rute Dijkstra Real-Time", type="primary"):
                total_m, path = dijkstra_distance(graph, start, end)
                st.success(f"Rute terpendek: **{' → '.join(path)}** (**{total_m:.1f} meter**)")
        else:
            st.warning("Pilih dua HP yang berbeda.")
