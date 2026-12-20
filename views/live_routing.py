import heapq
import numpy as np
import streamlit as st

# Setiap edge adalah vektor 4D di R^4: [x=Jarak, y=Waktu, z=Biaya, w=Kemacetan]
JAVA_GRAPH_4D = {
    "Jakarta": {
        "Bekasi": np.array([25.0, 0.8, 30.0, 8.0]),
        "Bogor": np.array([55.0, 1.3, 45.0, 7.0]),
        "Bandung": np.array([150.0, 3.0, 140.0, 6.0]),
    },
    "Bekasi": {
        "Jakarta": np.array([25.0, 0.8, 30.0, 8.0]),
        "Cikarang": np.array([20.0, 0.6, 25.0, 6.0]),
        "Karawang": np.array([35.0, 0.9, 40.0, 6.0]),
    },
    "Cikarang": {
        "Bekasi": np.array([20.0, 0.6, 25.0, 6.0]),
        "Karawang": np.array([20.0, 0.5, 22.0, 5.0]),
        "Bandung": np.array([120.0, 2.5, 115.0, 5.0]),
    },
    "Karawang": {
        "Bekasi": np.array([35.0, 0.9, 40.0, 6.0]),
        "Cikarang": np.array([20.0, 0.5, 22.0, 5.0]),
        "Bandung": np.array([100.0, 2.1, 100.0, 5.0]),
        "Cirebon": np.array([150.0, 2.4, 150.0, 4.0]),
    },
    "Bogor": {
        "Jakarta": np.array([55.0, 1.3, 45.0, 7.0]),
        "Bandung": np.array([120.0, 3.2, 85.0, 8.0]),
    },
    "Bandung": {
        "Jakarta": np.array([150.0, 3.0, 140.0, 6.0]),
        "Cikarang": np.array([120.0, 2.5, 115.0, 5.0]),
        "Karawang": np.array([100.0, 2.1, 100.0, 5.0]),
        "Bogor": np.array([120.0, 3.2, 85.0, 8.0]),
        "Cirebon": np.array([130.0, 2.2, 110.0, 4.0]),
        "Yogyakarta": np.array([400.0, 7.5, 320.0, 6.0]),
    },
    "Cirebon": {
        "Karawang": np.array([150.0, 2.4, 150.0, 4.0]),
        "Bandung": np.array([130.0, 2.2, 110.0, 4.0]),
        "Semarang": np.array([230.0, 3.5, 230.0, 3.0]),
    },
    "Semarang": {
        "Cirebon": np.array([230.0, 3.5, 230.0, 3.0]),
        "Yogyakarta": np.array([130.0, 2.5, 95.0, 5.0]),
        "Surabaya": np.array([350.0, 4.8, 340.0, 3.0]),
    },
    "Yogyakarta": {
        "Bandung": np.array([400.0, 7.5, 320.0, 6.0]),
        "Semarang": np.array([130.0, 2.5, 95.0, 5.0]),
        "Surabaya": np.array([325.0, 5.2, 260.0, 4.0]),
    },
    "Surabaya": {
        "Semarang": np.array([350.0, 4.8, 340.0, 3.0]),
        "Yogyakarta": np.array([325.0, 5.2, 260.0, 4.0]),
    },
}

def dijkstra_4d_linear(graph, start, end, w_vec):
    # Bobot tiap sisi dihitung dengan dot product: cost = w . v
    zero = np.zeros(4, dtype=float)
    queue = [(0.0, start, [start], zero)]
    visited = set()

    while queue:
        score, node, path, v_total = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)

        if node == end:
            return score, path, v_total

        for neighbor, v_edge in graph.get(node, {}).items():
            if neighbor not in visited:
                edge_score = float(np.dot(w_vec, v_edge))
                heapq.heappush(queue, (score + edge_score, neighbor, path + [neighbor], v_total + v_edge))

    return float("inf"), [], zero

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

    st.title("🗺️ Java Routing — Linear Algebra 4D (Dijkstra)")
    st.write(
        "Setiap jalur antar kota direpresentasikan sebagai vektor di ruang 4 dimensi "
        r"$\mathbb{R}^4$: $\mathbf{v} = [x, y, z, w]^T$."
    )

    cities = list(JAVA_GRAPH_4D.keys())
    col1, col2 = st.columns(2)
    with col1:
        start_city = st.selectbox("Kota Asal", cities, index=cities.index("Cikarang"))
    with col2:
        end_city = st.selectbox("Kota Tujuan", cities, index=cities.index("Surabaya"))

    st.subheader(r"Vektor Bobot $\mathbf{w} = [w_1, w_2, w_3, w_4]^T$")
    c1, c2 = st.columns(2)
    with c1:
        w1 = st.slider("w₁ — Skala Jarak (x)", 0.0, 1.0, 0.25, 0.05)
        w2 = st.slider("w₂ — Skala Waktu (y)", 0.0, 1.0, 0.25, 0.05)
    with c2:
        w3 = st.slider("w₃ — Skala Biaya (z)", 0.0, 1.0, 0.25, 0.05)
        w4 = st.slider("w₄ — Skala Kemacetan (w)", 0.0, 1.0, 0.25, 0.05)

    w_vec = np.array([w1, w2, w3, w4], dtype=float)

    if st.button("Hitung Rute Optimal (Dot Product 4D)", type="primary"):
        if start_city == end_city:
            st.warning("Kota asal dan tujuan sama. Silakan pilih kota yang berbeda.")
        elif np.linalg.norm(w_vec) == 0:
            st.warning(r"Vektor bobot $\mathbf{w}$ tidak boleh vektor nol.")
        else:
            score, path, v_total = dijkstra_4d_linear(JAVA_GRAPH_4D, start_city, end_city, w_vec)
            if path:
                with st.container(border=True):
                    st.success(f"Rute optimal: **{' → '.join(path)}**")

                    st.latex(
                        rf"\mathbf{{w}} = \begin{{bmatrix}} {w1:.2f} \\ {w2:.2f} \\ {w3:.2f} \\ {w4:.2f} \end{{bmatrix}}, \quad "
                        rf"\mathbf{{v}}_{{\text{{total}}}} = \sum \mathbf{{v}}_i = \begin{{bmatrix}} {v_total[0]:.1f} \\ {v_total[1]:.1f} \\ {v_total[2]:.1f} \\ {v_total[3]:.1f} \end{{bmatrix}}"
                    )

                    st.latex(
                        rf"\text{{Skor Linear}} = \mathbf{{w}} \cdot \mathbf{{v}}_{{\text{{total}}}} = {score:.2f}, \quad "
                        rf"\|\mathbf{{v}}_{{\text{{total}}}}\|_2 = {np.linalg.norm(v_total):.2f}"
                    )

                    # Matriks diagonal skala 4x4: M = diag(w1, w2, w3, w4)
                    M = np.diag(w_vec)
                    v_scaled = M @ v_total
                    st.latex(
                        rf"M \mathbf{{v}}_{{\text{{total}}}} = \begin{{bmatrix}} "
                        rf"{M[0,0]:.2f} & 0 & 0 & 0 \\ "
                        rf"0 & {M[1,1]:.2f} & 0 & 0 \\ "
                        rf"0 & 0 & {M[2,2]:.2f} & 0 \\ "
                        rf"0 & 0 & 0 & {M[3,3]:.2f} \end{{bmatrix}} "
                        rf"\begin{{bmatrix}} {v_total[0]:.1f} \\ {v_total[1]:.1f} \\ {v_total[2]:.1f} \\ {v_total[3]:.1f} \end{{bmatrix}} = "
                        rf"\begin{{bmatrix}} {v_scaled[0]:.2f} \\ {v_scaled[1]:.2f} \\ {v_scaled[2]:.2f} \\ {v_scaled[3]:.2f} \end{{bmatrix}}"
                    )
            else:
                st.error("Rute tidak ditemukan.")
