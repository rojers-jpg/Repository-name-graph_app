import heapq
import json
import math
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
from streamlit_js_eval import get_geolocation

@st.cache_resource
def get_live_devices():
    return {}  # {nama_hp: {"lat": float, "lon": float}}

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

def build_leaflet_map_html(devices, edges):
    points_js = json.dumps([
        {"name": name, "lat": info["lat"], "lon": info["lon"]}
        for name, info in devices.items()
    ])
    edges_js = json.dumps(edges)
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
      <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
      <style>
        html, body, #map {{ margin: 0; padding: 0; height: 100%; width: 100%; border-radius: 12px; }}
        .dist-label {{
          background: #111827;
          color: #ffffff;
          padding: 2px 6px;
          border-radius: 6px;
          font-size: 11px;
          font-weight: 600;
          white-space: nowrap;
          border: 1px solid #f9a8d4;
        }}
      </style>
    </head>
    <body>
      <div id="map"></div>
      <script>
        const points = {points_js};
        const edges = {edges_js};
        const map = L.map('map');

        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
          maxZoom: 19,
          attribution: '© OpenStreetMap'
        }}).addTo(map);

        const latlngs = [];
        points.forEach(p => {{
          const ll = [p.lat, p.lon];
          latlngs.push(ll);
          L.circleMarker(ll, {{
            radius: 9,
            fillColor: '#db2777',
            color: '#111827',
            weight: 2,
            opacity: 1,
            fillOpacity: 0.95
          }}).addTo(map).bindTooltip(p.name, {{ permanent: true, direction: 'top', offset: [0, -8] }});
        }});

        edges.forEach(e => {{
          const line = L.polyline([[e.lat1, e.lon1], [e.lat2, e.lon2]], {{
            color: '#db2777',
            weight: 3,
            dashArray: '6, 6'
          }}).addTo(map);
          const midLat = (e.lat1 + e.lat2) / 2;
          const midLon = (e.lon1 + e.lon2) / 2;
          L.marker([midLat, midLon], {{
            icon: L.divIcon({{
              className: '',
              html: `<div class="dist-label">${{e.dist.toFixed(1)}} m</div>`,
              iconAnchor: [25, 10]
            }})
          }}).addTo(map);
        }});

        if (latlngs.length === 1) {{
          map.setView(latlngs[0], 17);
        }} else if (latlngs.length > 1) {{
          map.fitBounds(latlngs, {{ padding: [50, 50], maxZoom: 18 }});
        }}
      </script>
    </body>
    </html>
    """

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

    st.title("📡 Live HP Tracking & Garis Rute (R² → R⁴)")
    st.write(
        "Setiap perangkat yang membuka halaman ini akan tampil di peta lengkap dengan "
        "garis penghubung, jarak (meter), dan perhitungan vektor **R² / R³ / R⁴**."
    )

    devices = get_live_devices()

    with st.container(border=True):
        st.subheader("1. Hubungkan Perangkat")
        nama = st.text_input("Nama HP / Teman", placeholder="Contoh: HP A / Rojer")
        loc = get_geolocation()

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("📍 Update GPS Real-Time", type="primary", use_container_width=True):
                if not nama.strip():
                    st.warning("Isi nama HP dulu.")
                elif len(devices) >= 4 and nama.strip() not in devices:
                    st.error("Maksimal 4 perangkat (Ruang R⁴).")
                elif loc and "coords" in loc:
                    devices[nama.strip()] = {
                        "lat": loc["coords"]["latitude"],
                        "lon": loc["coords"]["longitude"],
                    }
                    st.success(f"Perangkat **{nama.strip()}** terhubung!")
                    st.rerun()
                else:
                    st.warning("Izinkan akses lokasi (GPS) di browser lalu coba lagi.")
        with col_b:
            if st.button("🔄 Refresh Peta", use_container_width=True):
                st.rerun()

        if st.button("🗑️ Reset Semua Perangkat"):
            devices.clear()
            st.rerun()

    names = list(devices.keys())
    n = len(names)

    st.subheader(f"2. Peta Pelacakan Real-Time ({n}/4 Perangkat Aktif)")
    if n == 0:
        st.info("Belum ada perangkat yang terhubung. Isi nama lalu tekan **Update GPS Real-Time**.")
        return

    # Hitung jarak & garis penghubung antar semua pasangan perangkat
    edges = []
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
            edges.append({
                "from": a,
                "to": b,
                "lat1": devices[a]["lat"],
                "lon1": devices[a]["lon"],
                "lat2": devices[b]["lat"],
                "lon2": devices[b]["lon"],
                "dist": d,
            })

    # Tampilkan peta interaktif dengan garis & label jarak
    components.html(build_leaflet_map_html(devices, edges), height=420)

    if n < 2:
        st.info("Hubungkan minimal **2 perangkat** supaya garis penghubung dan perhitungan **R²** muncul di bawah peta.")
        return

    # Hasil perkiraan & perhitungan vektor R2 / R3 / R4 di bawah peta
    with st.container(border=True):
        st.subheader(f"3. Hasil Perkiraan Jarak & Perhitungan Ruang R^{n}")
        for e in edges:
            st.write(f"• Jarak **{e['from']} ↔ {e['to']}**: **{e['dist']:.1f} meter**")

        ref_lat, ref_lon = devices[names[0]]["lat"], devices[names[0]]["lon"]
        pos_vectors = {
            name: latlon_to_xy_meters(devices[name]["lat"], devices[name]["lon"], ref_lat, ref_lon)
            for name in names
        }

        if n == 2:
            d12 = edges[0]["dist"]
            p_diff = pos_vectors[names[1]] - pos_vectors[names[0]]
            st.latex(
                rf"\Delta \mathbf{{v}} \in \mathbb{{R}}^2 = "
                rf"\begin{{bmatrix}} {p_diff[0]:.1f} \\ {p_diff[1]:.1f} \end{{bmatrix}} \text{{ m}}, \quad "
                rf"\|\Delta \mathbf{{v}}\|_2 = \sqrt{{({p_diff[0]:.1f})^2 + ({p_diff[1]:.1f})^2}} = {d12:.1f} \text{{ m}}"
            )
        elif n == 3:
            d0, d1, d2 = edges[0]["dist"], edges[1]["dist"], edges[2]["dist"]
            st.latex(
                rf"\mathbf{{v}} \in \mathbb{{R}}^3 = "
                rf"\begin{{bmatrix}} {d0:.1f} \\ {d1:.1f} \\ {d2:.1f} \end{{bmatrix}} \text{{ m}}"
            )
        else:
            vals = [e["dist"] for e in edges[:4]]
            st.latex(
                rf"\mathbf{{v}} \in \mathbb{{R}}^4 = "
                rf"\begin{{bmatrix}} {vals[0]:.1f} \\ {vals[1]:.1f} \\ {vals[2]:.1f} \\ {vals[3]:.1f} \end{{bmatrix}} \text{{ m}}"
            )

        c1, c2 = st.columns(2)
        with c1:
            start = st.selectbox("Dari Perangkat", names, index=0)
        with c2:
            end = st.selectbox("Ke Perangkat", names, index=n - 1)

        if st.button("Hitung Rute Dijkstra", type="primary"):
            if start == end:
                st.warning("Pilih dua perangkat yang berbeda.")
            else:
                total_m, path = dijkstra_distance(graph, start, end)
                st.success(f"Rute terpendek: **{' → '.join(path)}** (**{total_m:.1f} meter**)")
