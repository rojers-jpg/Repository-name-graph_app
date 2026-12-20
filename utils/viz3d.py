"""Visualisasi interaktif Plotly: globe 3D dan graf 3D."""
import math
import networkx as nx
import plotly.graph_objects as go


def _center(coords, path):
    """Titik tengah rute (rata-rata melingkar untuk bujur) agar globe langsung menghadap rute."""
    lats = [coords[c]["Lat"] for c in path]
    lons = [math.radians(coords[c]["Lon"]) for c in path]
    lon = math.degrees(math.atan2(sum(math.sin(x) for x in lons), sum(math.cos(x) for x in lons)))
    return sum(lats) / len(lats), lon


def globe_3d(cities_df, roads_df, path):
    coords = cities_df.set_index("Kota")[["Lat", "Lon"]].to_dict("index")
    fig = go.Figure()

    lons, lats = [], []
    for _, r in roads_df.iterrows():
        a, b = coords[r["Dari"]], coords[r["Ke"]]
        lons += [a["Lon"], b["Lon"], None]
        lats += [a["Lat"], b["Lat"], None]
    fig.add_trace(go.Scattergeo(lon=lons, lat=lats, mode="lines", hoverinfo="skip",
                                line=dict(width=1, color="rgba(100,100,120,0.45)"),
                                name="Jaringan rute"))

    fig.add_trace(go.Scattergeo(
        lon=[coords[c]["Lon"] for c in path], lat=[coords[c]["Lat"] for c in path],
        mode="lines+markers", text=path, hoverinfo="text",
        line=dict(width=4, color="#e11d48"), marker=dict(size=7, color="#e11d48"),
        name="Rute terpendek"))

    fig.add_trace(go.Scattergeo(
        lon=cities_df["Lon"], lat=cities_df["Lat"], mode="markers",
        text=cities_df["Kota"], hoverinfo="text",
        marker=dict(size=5, color="#4338ca"), name="Kota"))

    clat, clon = _center(coords, path)
    fig.update_geos(
        projection_type="orthographic", projection_rotation=dict(lon=clon, lat=clat),
        showland=True, landcolor="#e5e7eb", showocean=True, oceancolor="#dbeafe",
        showcountries=True, countrycolor="#9ca3af", showcoastlines=True,
        coastlinecolor="#6b7280", showlakes=False, bgcolor="rgba(0,0,0,0)")
    fig.update_layout(height=560, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=-0.02), dragmode="pan")
    return fig


def graph_3d(G, path):
    pos = nx.spring_layout(G, dim=3, seed=7)
    path_edges = {frozenset(e) for e in zip(path[:-1], path[1:])}
    fig = go.Figure()

    def _edge_trace(edges, color, width, name):
        x, y, z = [], [], []
        for u, v in edges:
            x += [pos[u][0], pos[v][0], None]
            y += [pos[u][1], pos[v][1], None]
            z += [pos[u][2], pos[v][2], None]
        return go.Scatter3d(x=x, y=y, z=z, mode="lines", hoverinfo="skip", name=name,
                            line=dict(color=color, width=width))

    other = [e for e in G.edges() if frozenset(e) not in path_edges]
    fig.add_trace(_edge_trace(other, "rgba(120,120,140,0.45)", 2, "Rute lain"))
    fig.add_trace(_edge_trace([(u, v) for u, v in zip(path[:-1], path[1:])],
                              "#e11d48", 7, "Rute terpendek"))

    nodes = list(G.nodes())
    on = set(path)
    fig.add_trace(go.Scatter3d(
        x=[pos[n][0] for n in nodes], y=[pos[n][1] for n in nodes], z=[pos[n][2] for n in nodes],
        mode="markers+text", text=[n if n in on else "" for n in nodes],
        textposition="top center", hovertext=nodes, hoverinfo="text", name="Kota",
        marker=dict(size=[8 if n in on else 4 for n in nodes],
                    color=["#e11d48" if n in on else "#4338ca" for n in nodes])))

    axis = dict(visible=False)
    fig.update_layout(height=560, margin=dict(l=0, r=0, t=10, b=0),
                      scene=dict(xaxis=axis, yaxis=axis, zaxis=axis),
                      legend=dict(orientation="h", y=-0.02))
    return fig
