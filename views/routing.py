import heapq
import streamlit as st
import pandas as pd

# Format edge: (jarak_km, waktu_jam, biaya_ribu_rp, skor_macet_1_10)
JAVA_GRAPH_4D = {
    "Jakarta": {
        "Bekasi": (25, 0.8, 30, 8),
        "Bogor": (55, 1.3, 45, 7),
        "Bandung": (150, 3.0, 140, 6),
    },
    "Bekasi": {
        "Jakarta": (25, 0.8, 30, 8),
        "Cikarang": (20, 0.6, 25, 6),
        "Karawang": (35, 0.9, 40, 6),
    },
    "Cikarang": {
        "Bekasi": (20, 0.6, 25, 6),
        "Karawang": (20, 0.5, 22, 5),
        "Bandung": (120, 2.5, 115, 5),
    },
    "Karawang": {
        "Bekasi": (35, 0.9, 40, 6),
        "Cikarang": (20, 0.5, 22, 5),
        "Bandung": (100, 2.1, 100, 5),
        "Cirebon": (150, 2.4, 150, 4),
    },
    "Bogor": {
        "Jakarta": (55, 1.3, 45, 7),
        "Bandung": (120, 3.2, 85, 8),
    },
    "Bandung": {
        "Jakarta": (150, 3.0, 140, 6),
        "Cikarang": (120, 2.5, 115, 5),
        "Karawang": (100, 2.1, 100, 5),
        "Bogor": (120, 3.2, 85, 8),
        "Cirebon": (130, 2.2, 110, 4),
        "Yogyakarta": (400, 7.5, 320, 6),
    },
    "Cirebon": {
        "Karawang": (150, 2.4, 150, 4),
        "Bandung": (130, 2.2, 110, 4),
        "Semarang": (230, 3.5, 230, 3),
    },
    "Semarang": {
        "Cirebon": (230, 3.5, 230, 3),
        "Yogyakarta": (130, 2.5, 95, 5),
        "Surabaya": (350, 4.8, 340, 3),
    },
    "Yogyakarta": {
        "Bandung": (400, 7.5, 320, 6),
        "Semarang": (130, 2.5, 95, 5),
        "Surabaya": (325, 5.2, 260, 4),
    },
    "Surabaya": {
        "Semarang": (350, 4.8, 340, 3),
        "Yogyakarta": (325, 5.2, 260, 4),
    },
}

def dijkstra_4d(graph, start, end, w_dist, w_time, w_cost, w_traffic):
    # Normalisasi kasar supaya keempat dimensi seimbang saat digabung
    queue = [(0.0, start, [start], (0.0, 0.0, 0.0, 0.0))]
    visited = set()

    while queue:
        score, node, path, totals = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)

        if node == end:
            return score, path, totals

        for neighbor, (d, t, c, tr) in graph.get(node, {}).items():
            if neighbor not in visited:
                edge_score = (
                    w_dist * (d / 100.0)
                    + w_time * (t / 2.0)
                    + w_cost * (c / 100.0)
                    + w_traffic * (tr / 5.0)
                )
                new_totals = (
                    totals[0] + d,
                    totals[1] + t,
                    totals[2] + c,
                    totals[3] + tr,
                )
                heapq.heappush(queue, (score + edge_score, neighbor, path + [neighbor], new_totals))

    return float("inf"), [], (0, 0, 0, 0)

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

    st.title("🗺️ Java Routing — Dijkstra 4 Dimensi")
    st.write(
        "Cari rute optimal antar kota di Pulau Jawa menggunakan 4 dimensi bobot: "
        "**Jarak (km)**, **Waktu (jam)**, **Biaya (Rp ribu)**, dan **Kemacetan (1–10)**."
    )

    cities = list(JAVA_GRAPH_4D.keys())
    col1, col2 = st.columns(2)
    with col1:
        start_city = st.selectbox("Kota Asal", cities, index=cities.index("Cikarang"))
    with col2:
        end_city = st.selectbox("Kota Tujuan", cities, index=cities.index("Surabaya"))

    st.subheader("Atur Bobot 4 Dimensi (Prioritas)")
    c1, c2 = st.columns(2)
    with c1:
        w_dist = st.slider("1. Jarak (km)", 0.0, 1.0, 0.25, 0.05)
        w_time = st.slider("2. Waktu Tempuh (jam)", 0.0, 1.0, 0.25, 0.05)
    with c2:
        w_cost = st.slider("3. Biaya Tol/BBM (Rp ribu)", 0.0, 1.0, 0.25, 0.05)
        w_traffic = st.slider("4. Skor Kemacetan (1–10)", 0.0, 1.0, 0.25, 0.05)

    if st.button("Cari Rute Optimal 4D", type="primary"):
        if start_city == end_city:
            st.warning("Kota asal dan tujuan sama. Silakan pilih kota yang berbeda.")
        elif (w_dist + w_time + w_cost + w_traffic) == 0:
            st.warning("Minimal satu bobot dimensi harus lebih dari 0.")
        else:
            score, path, (tot_d, tot_t, tot_c, tot_tr) = dijkstra_4d(
                JAVA_GRAPH_4D, start_city, end_city, w_dist, w_time, w_cost, w_traffic
            )
            if path:
                with st.container(border=True):
                    st.success(f"Rute optimal: **{' → '.join(path)}** (Skor Gabungan: **{score:.2f}**)")
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Total Jarak", f"{tot_d:.0f} km")
                    m2.metric("Total Waktu", f"{tot_t:.1f} jam")
                    m3.metric("Total Biaya", f"Rp {tot_c:.0f} rb")
                    m4.metric("Skor Macet", f"{tot_tr:.0f}")

                    steps = []
                    for i in range(len(path) - 1):
                        a, b = path[i], path[i + 1]
                        d, t, c, tr = JAVA_GRAPH_4D[a][b]
                        steps.append({
                            "Dari": a,
                            "Ke": b,
                            "Jarak (km)": d,
                            "Waktu (jam)": t,
                            "Biaya (Rp rb)": c,
                            "Macet (1-10)": tr,
                        })
                    st.dataframe(pd.DataFrame(steps), use_container_width=True, hide_index=True)
            else:
                st.error("Rute tidak ditemukan.")
