import heapq
import math
import numpy as np
import pandas as pd
import streamlit as st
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
    """Konversi koordinat GPS ke bidang Kartesius (x, y) dalam meter relatif ke titik referensi."""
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

    st.title("🗺️ Live HP Tracking & Linear Map (R² → R⁴)")
    st.write(
        "Melacak posisi HP secara real-time di peta dengan konversi koordinat ke vektor posisi linear "
        "dan perhitungan rute terpendek Dijkstra."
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

    st.subheader(f"2. Peta Pelacakan Real-Time ({n}/4 HP Aktif)")
    if n == 0:
        st.info("Belum ada HP yang terhubung. Tekan **Update GPS Real-Time** untuk mulai melacak.")
        return

    # Tampilkan titik semua HP di peta
    map_rows = [
        {"lat": devices[name]["lat"], "lon": devices[name]["lon"], "nama": name}
        for name in names
    ]
    st.map(pd.DataFrame(map_rows), zoom=15)

    if n < 2:
        st.info("Minimal **2 HP** harus terhubung untuk menghitung vektor selisih, interpolasi linear, dan Dijkstra.")
        return

    # Referensi titik nol (HP pertama)
    ref_lat, ref_lon = devices[names[0]]["lat"], devices[names[0]]["lon"]
    pos_vectors = {
        name: latlon_to_xy_meters(devices[name]["lat"], devices[name]["lon"], ref_lat, ref_lon)
        for name in names
    }

    # Graf jarak antar HP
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
        st.subheader(f"3. Analisis Vektor Linear (Ruang R^{n})")
        c1, c2 = st.columns(2)
        with c1:
            start = st.selectbox("Dari HP (P₁)", names, index=0)
        with c2:
            end = st.selectbox("Ke HP (P₂)", names, index=n - 1)

        t_val = st.slider("Parameter Interpolasi Linear (t)", 0.0, 1.0, 0.5, 0.05)

        if start != end:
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

            # Hitung koordinat titik interpolasi di peta
            interp_lat = devices[start]["lat"] + t_val * (devices[end]["lat"] - devices[start]["lat"])
            interp_lon = devices[start]["lon"] + t_val * (devices[end]["lon"] - devices[start]["lon"])
            st.caption(f"Koordinat titik interpolasi linear pada t={t_val:.2f}: `{interp_lat:.6f}, {interp_lon:.6f}`")

            if st.button("Hitung Rute Dijkstra Real-Time", type="primary"):
                total_m, path = dijkstra_distance(graph, start, end)
                st.success(f"Rute terpendek: **{' → '.join(path)}** (**{total_m:.1f} meter**)")
        else:
            st.warning("Pilih dua HP yang berbeda.")
