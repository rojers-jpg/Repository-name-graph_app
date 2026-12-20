"""Fungsi bantu graf: parsing edge list, matriks, dan gambar."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd


def parse_edges(text: str, directed: bool, weighted: bool) -> nx.Graph:
    """Format tiap baris: 'A B' atau 'A B 5' (bobot). Baris kosong / diawali # diabaikan."""
    G = nx.DiGraph() if directed else nx.Graph()
    for n, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.replace(",", " ").replace("-", " ").split()
        if len(parts) < 2:
            raise ValueError(f"Baris {n} tidak valid: '{raw}'. Gunakan format 'A B' atau 'A B 5'.")
        u, v = parts[0], parts[1]
        w = 1.0
        if weighted and len(parts) >= 3:
            try:
                w = float(parts[2])
            except ValueError:
                raise ValueError(f"Bobot pada baris {n} bukan angka: '{parts[2]}'.")
        G.add_edge(u, v, weight=w)
    return G


def graph_to_matrix(G: nx.Graph) -> pd.DataFrame:
    nodes = sorted(G.nodes(), key=str)
    M = nx.to_numpy_array(G, nodelist=nodes, weight="weight")
    return pd.DataFrame(M, index=nodes, columns=nodes)


def matrix_to_graph(df: pd.DataFrame, directed: bool) -> nx.Graph:
    A = df.to_numpy(dtype=float)
    labels = [str(x) for x in df.index]
    if not directed:
        A = np.maximum(A, A.T)  # simetriskan
    G = nx.DiGraph() if directed else nx.Graph()
    G.add_nodes_from(labels)
    n = len(labels)
    for i in range(n):
        for j in range(n):
            if A[i, j] != 0 and (directed or j >= i):
                G.add_edge(labels[i], labels[j], weight=A[i, j])
    return G


def draw_graph(G: nx.Graph, show_weights=True, highlight_path=None, title=None):
    fig, ax = plt.subplots(figsize=(6.5, 4.8))
    if G.number_of_nodes() == 0:
        ax.text(0.5, 0.5, "Graf kosong", ha="center", va="center")
        ax.axis("off")
        return fig
    pos = nx.spring_layout(G, seed=7)
    nx.draw_networkx_nodes(G, pos, node_color="#4338ca", node_size=750, ax=ax)
    nx.draw_networkx_labels(G, pos, font_color="white", font_size=10, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color="#9ca3af", width=1.8, ax=ax,
                           arrows=G.is_directed(), arrowsize=18, node_size=750)
    if highlight_path and len(highlight_path) > 1:
        pe = list(zip(highlight_path[:-1], highlight_path[1:]))
        nx.draw_networkx_edges(G, pos, edgelist=pe, edge_color="#06b6d4", width=4, ax=ax,
                               arrows=G.is_directed(), node_size=750)
    if show_weights:
        labels = {(u, v): (int(d["weight"]) if float(d["weight"]).is_integer() else round(d["weight"], 2))
                  for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=9, ax=ax)
    if title:
        ax.set_title(title)
    ax.axis("off")
    fig.tight_layout()
    return fig


def analyze(G: nx.Graph) -> dict:
    if G.number_of_nodes() == 0:
        return {}
    if G.is_directed():
        connected = nx.is_weakly_connected(G)
    else:
        connected = nx.is_connected(G)
    return {
        "Jumlah node": G.number_of_nodes(),
        "Jumlah edge": G.number_of_edges(),
        "Terhubung": "Ya" if connected else "Tidak",
        "Kepadatan (density)": round(nx.density(G), 3),
    }


def degree_table(G: nx.Graph) -> pd.DataFrame:
    if G.is_directed():
        rows = [{"Node": n, "In-degree": G.in_degree(n), "Out-degree": G.out_degree(n),
                 "Total": G.degree(n)} for n in sorted(G.nodes(), key=str)]
    else:
        rows = [{"Node": n, "Derajat": G.degree(n)} for n in sorted(G.nodes(), key=str)]
    return pd.DataFrame(rows)
