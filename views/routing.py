import math
import folium
import networkx as nx
import streamlit as st
from streamlit_folium import st_folium
from data.cities import CITIES, ROADS
from utils.style import section_title
from utils.dijkstra import dijkstra
from utils import graph_utils as gu
from utils.viz3d import globe_3d, graph_3d

JAVA_CODE = '''import java.util.*;

public class CityRouting {
    static class Edge {
        String to; double w;
        Edge(String to, double w) { this.to = to; this.w = w; }
    }

    public static void main(String[] args) {
        Map<String, List<Edge>> graph = new HashMap<>();
        addRoad(graph, "Jakarta", "Singapore", 892);
        addRoad(graph, "Singapore", "Dubai", 5844);
        // ... tambahkan rute lain
        shortestPath(graph, "Jakarta", "Dubai");
    }

    static void addRoad(Map<String, List<Edge>> g, String a, String b, double w) {
        g.computeIfAbsent(a, k -> new ArrayList<>()).add(new Edge(b, w));
        g.computeIfAbsent(b, k -> new ArrayList<>()).add(new Edge(a, w));
    }

    static void shortestPath(Map<String, List<Edge>> g, String src, String dst) {
        Map<String, Double> dist = new HashMap<>();
        Map<String, String> prev = new HashMap<>();
        for (String c : g.keySet()) dist.put(c, Double.POSITIVE_INFINITY);
        dist.put(src, 0.0);

        PriorityQueue<Map.Entry<String, Double>> pq =
            new PriorityQueue<>(Map.Entry.comparingByValue());
        pq.add(new AbstractMap.SimpleEntry<>(src, 0.0));

        while (!pq.isEmpty()) {
            var cur = pq.poll();
            String u = cur.getKey();
            if (cur.getValue() > dist.get(u)) continue;
            for (Edge e : g.getOrDefault(u, List.of())) {
                double nd = dist.get(u) + e.w;
                if (nd < dist.get(e.to)) {
                    dist.put(e.to, nd);
                    prev.put(e.to, u);
                    pq.add(new AbstractMap.SimpleEntry<>(e.to, nd));
                }
            }
        }
        LinkedList<String> path = new LinkedList<>();
        for (String at = dst; at != null; at = prev.get(at)) path.addFirst(at);
        System.out.println(path + " = " + dist.get(dst) + " km");
    }
}
'''


def _fix(a_lon, b_lon):
    """Geser bujur supaya garis tidak melintang melewati seluruh peta (batas tanggal)."""
    if abs(a_lon - b_lon) > 180:
        if a_lon < b_lon:
            a_lon += 360
        else:
            b_lon += 360
    return a_lon, b_lon


@st.cache_data
def _build():
    G = nx.Graph()
    for _, r in ROADS.iterrows():
        G.add_edge(r["Dari"], r["Ke"], weight=float(r["Jarak (km)"]))
    adj = {n: {v: G[n][v]["weight"] for v in G[n]} for n in G.nodes}
    return G, adj


def render():
    section_title("🗺️ City Routing dengan Dijkstra")
    st.markdown("Pilih kota asal dan tujuan untuk mencari **rute terpendek** di jaringan kota-kota besar dunia. "
                "_Jarak adalah jarak lurus di permukaan bumi (rumus Haversine) untuk keperluan edukasi._")
    G, adj = _build()
    cities = sorted(G.nodes)

    c1, c2 = st.columns(2)
    src = c1.selectbox("Kota asal", cities, index=cities.index("Jakarta"))
    dst = c2.selectbox("Kota tujuan", cities, index=cities.index("London"))
    if src == dst:
        st.warning("Kota asal dan tujuan sama. Pilih kota yang berbeda.")
        return

    dist, path, steps = dijkstra(adj, src, dst)
    if math.isinf(dist):
        st.error("Tidak ada jalur antara kedua kota.")
        return

    # validasi dengan NetworkX
    nx_dist = nx.dijkstra_path_length(G, src, dst, weight="weight")
    ok = abs(nx_dist - dist) < 1e-9

    m1, m2, m3 = st.columns(3)
    m1.metric("Total jarak", f"{dist:g} km")
    m2.metric("Jumlah kota dilalui", len(path))
    m3.metric("Validasi NetworkX", "Cocok ✅" if ok else "Beda ❌")
    st.success(" → ".join(path))

    tab_map, tab_globe, tab_graph, tab_graph3d, tab_steps, tab_data, tab_java = st.tabs(
        ["Peta 2D", "Globe 3D", "Graf 2D", "Graf 3D", "Langkah Dijkstra", "Data", "Kode Java"])

    with tab_map:
        coords = CITIES.set_index("Kota")[["Lat", "Lon"]].to_dict("index")
        m = folium.Map(location=[20, 10], zoom_start=2, tiles="OpenStreetMap")
        for _, r in ROADS.iterrows():
            a, b = coords[r["Dari"]], coords[r["Ke"]]
            alon, blon = _fix(a["Lon"], b["Lon"])
            folium.PolyLine([(a["Lat"], alon), (b["Lat"], blon)],
                            color="#9ca3af", weight=1.5, opacity=.6).add_to(m)
        route = []
        for i, c in enumerate(path):
            lon = coords[c]["Lon"]
            if route and abs(lon - route[-1][1]) > 180:
                lon += 360 if lon < route[-1][1] else -360
            route.append((coords[c]["Lat"], lon))
        folium.PolyLine(route, color="#e11d48", weight=5, opacity=.9,
                        tooltip=f"{dist:g} km").add_to(m)
        for c, v in coords.items():
            on = c in path
            folium.CircleMarker((v["Lat"], v["Lon"]), radius=8 if on else 5,
                                color="#e11d48" if on else "#4338ca", fill=True,
                                fill_opacity=.9, tooltip=c).add_to(m)
        st_folium(m, height=480, use_container_width=True, returned_objects=[])

    with tab_globe:
        st.caption("Seret untuk memutar globe, scroll untuk zoom. Garis merah = rute terpendek.")
        st.plotly_chart(globe_3d(CITIES, ROADS, path), width="stretch")
    with tab_graph:
        st.caption("Tampilan graf 2D (node dan edge digambar di bidang datar).")
        st.pyplot(gu.draw_graph(G, show_weights=False, highlight_path=path))
    with tab_graph3d:
        st.caption("Graf di ruang 3D. Seret untuk memutar, scroll untuk zoom. Posisi node hanya tata letak, bukan lokasi asli.")
        st.plotly_chart(graph_3d(G, path), width="stretch")
    with tab_steps:
        st.dataframe(steps, hide_index=True, width="stretch")
    with tab_data:
        a, b = st.columns(2)
        a.markdown("**Kota**"); a.dataframe(CITIES, hide_index=True, width="stretch")
        b.markdown("**Jarak antar kota**"); b.dataframe(ROADS, hide_index=True, width="stretch")
    with tab_java:
        st.caption("Dokumentasi versi Java dari sistem routing (Dijkstra dengan PriorityQueue).")
        st.code(JAVA_CODE, language="java")
