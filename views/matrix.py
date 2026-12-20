import numpy as np
import pandas as pd
import streamlit as st
from utils.style import section_title
from utils import graph_utils as gu


def _blank(n):
    labels = [chr(65 + i) if i < 26 else f"N{i+1}" for i in range(n)]
    M = np.zeros((n, n))
    # contoh awal
    for u, v in [(0, 1), (0, 2), (1, 2), (2, 3)][: max(0, n - 1)]:
        if u < n and v < n:
            M[u, v] = M[v, u] = 1
    return pd.DataFrame(M, index=labels, columns=labels)


def render():
    section_title("🧮 Adjacency Matrix Interaktif")
    st.markdown(
        "Edit sel matriks (0 = tidak ada edge, angka > 0 = ada edge/bobot). "
        "Graf akan digambar ulang secara real-time."
    )
    st.session_state.setdefault("m_reset", 0)
    c0, c1, c2 = st.columns([1, 1, 1])
    n = c0.number_input("Jumlah node", 2, 12, 4, step=1)
    directed = c1.toggle("Graf berarah", value=False)
    if c2.button("🔄 Reset matriks"):
        st.session_state["m_reset"] += 1

    tab1, tab2 = st.tabs(["Matriks → Graf", "Edge list → Matriks"])

    with tab1:
        key = f"ed_{n}_{st.session_state['m_reset']}"
        left, right = st.columns([1, 1.2])
        with left:
            edited = st.data_editor(_blank(int(n)), key=key, width="stretch",
                                    num_rows="fixed")
        edited = edited.fillna(0)
        if not directed and not np.allclose(edited.to_numpy(float), edited.to_numpy(float).T):
            st.info("Graf tidak berarah: matriks otomatis disimetriskan (nilai terbesar dipakai).")
        G = gu.matrix_to_graph(edited, directed)
        with right:
            st.pyplot(gu.draw_graph(G, show_weights=True))
        st.download_button("⬇️ Download matriks (CSV)", edited.to_csv().encode("utf-8"),
                           file_name="adjacency_matrix.csv", mime="text/csv")
        st.markdown("**Edge list hasil konversi**")
        rows = [{"Dari": u, "Ke": v, "Bobot": d["weight"]} for u, v, d in G.edges(data=True)]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

    with tab2:
        text = st.text_area("Edge list (A B bobot)", "A B 1\nB C 2\nC D 3\nD A 4", height=150, key="el2")
        d2 = st.toggle("Berarah", key="d2")
        try:
            G2 = gu.parse_edges(text, d2, True)
        except ValueError as e:
            st.error(str(e))
            return
        if G2.number_of_nodes():
            st.dataframe(gu.graph_to_matrix(G2), width="stretch")
