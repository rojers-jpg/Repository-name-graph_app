import streamlit as st
from utils.style import section_title
from utils import graph_utils as gu

DEFAULT = """# Format: NodeA NodeB [bobot]
A B 4
A C 2
B C 5
B D 10
C E 3
E D 4
D F 11
"""


def render():
    section_title("📈 Visualisasi Graf Dasar")
    st.markdown(
        "Graf **G = (V, E)** terdiri dari himpunan simpul (node) dan sisi (edge). "
        "Masukkan edge list di bawah, satu edge per baris."
    )
    c1, c2 = st.columns([1, 1.3])
    with c1:
        directed = st.toggle("Graf berarah (directed)", value=False)
        weighted = st.toggle("Graf berbobot (weighted)", value=True)
        text = st.text_area("Edge list", DEFAULT, height=230)
        try:
            G = gu.parse_edges(text, directed, weighted)
        except ValueError as e:
            st.error(str(e))
            return
    with c2:
        if G.number_of_nodes() == 0:
            st.warning("Belum ada edge. Tambahkan minimal satu baris.")
            return
        st.pyplot(gu.draw_graph(G, show_weights=weighted))

    section_title("🔎 Analisis")
    stats = gu.analyze(G)
    cols = st.columns(len(stats))
    for col, (k, v) in zip(cols, stats.items()):
        col.metric(k, v)
    a, b = st.columns(2)
    with a:
        st.markdown("**Derajat tiap node**")
        st.dataframe(gu.degree_table(G), hide_index=True, width="stretch")
    with b:
        st.markdown("**Adjacency matrix**")
        st.dataframe(gu.graph_to_matrix(G), width="stretch")
