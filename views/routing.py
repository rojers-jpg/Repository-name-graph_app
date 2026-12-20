import heapq
import streamlit as st
import pandas as pd

def dijkstra(graph, start, end):
    queue = [(0, start, [start])]
    visited = set()
    while queue:
        (cost, node, path) = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)
        if node == end:
            return cost, path
        for neighbor, weight in graph.get(node, {}).items():
            if neighbor not in visited:
                heapq.heappush(queue, (cost + weight, neighbor, path + [neighbor]))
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

    st.title("🗺️ Java Routing (Dijkstra)")
    st.write("Fitur tambahan untuk mencari rute kota terpendek di Pulau Jawa menggunakan algoritma Dijkstra.")

    java_graph = {
        "Jakarta": {"Bekasi": 25, "Bogor": 55, "Bandung": 150},
        "Bekasi": {"Jakarta": 25, "Cikarang": 20, "Karawang": 35},
        "Cikarang": {"Bekasi": 20, "Karawang": 20, "Bandung": 120},
        "Karawang": {"Bekasi": 35, "Cikarang": 20, "Bandung": 100, "Cirebon": 150},
        "Bogor": {"Jakarta": 55, "Bandung": 120},
        "Bandung": {"Jakarta": 150, "Cikarang": 120, "Karawang": 100, "Bogor": 120, "Cirebon": 130, "Yogyakarta": 400},
        "Cirebon": {"Karawang": 150, "Bandung": 130, "Semarang": 230},
        "Semarang": {"Cirebon": 230, "Yogyakarta": 130, "Surabaya": 350},
        "Yogyakarta": {"Bandung": 400, "Semarang": 130, "Surabaya": 325},
        "Surabaya": {"Semarang": 350, "Yogyakarta": 325},
    }

    cities = list(java_graph.keys())
    col1, col2 = st.columns(2)
    with col1:
        start_city = st.selectbox("Kota Asal", cities, index=cities.index("Cikarang"))
    with col2:
        end_city = st.selectbox("Kota Tujuan", cities, index=cities.index("Surabaya"))

    if st.button("Cari Rute Terpendek", type="primary"):
        if start_city == end_city:
            st.warning("Kota asal dan tujuan sama. Silakan pilih kota yang berbeda.")
        else:
            distance, path = dijkstra(java_graph, start_city, end_city)
            if path:
                with st.container(border=True):
                    st.success(f"Rute terpendek: **{' → '.join(path)}** (Total jarak: **{distance} km**)")
                    steps = []
                    total = 0
                    for i in range(len(path) - 1):
                        a, b = path[i], path[i + 1]
                        d = java_graph[a][b]
                        total += d
                        steps.append({"Dari": a, "Ke": b, "Jarak (km)": d, "Akumulasi (km)": total})
                    st.dataframe(pd.DataFrame(steps), use_container_width=True, hide_index=True)
            else:
                st.error("Rute tidak ditemukan.")
