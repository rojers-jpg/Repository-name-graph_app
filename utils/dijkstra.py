"""Implementasi Dijkstra sendiri (dengan jejak langkah) untuk dibandingkan dengan NetworkX."""
import heapq
import math
import pandas as pd


def dijkstra(adj: dict, source: str, target: str):
    """adj: {node: {tetangga: bobot}}. Return (jarak, jalur, tabel_langkah)."""
    dist = {n: math.inf for n in adj}
    prev = {n: None for n in adj}
    dist[source] = 0
    heap = [(0, source)]
    visited = set()
    steps = []

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        updated = []
        for v, w in adj[u].items():
            if v not in visited and d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
                updated.append(f"{v}={dist[v]:g}")
        steps.append({
            "Langkah": len(steps) + 1,
            "Node diproses": u,
            "Jarak node": f"{d:g}",
            "Update tetangga": ", ".join(updated) if updated else "-",
        })
        if u == target:
            break

    if dist[target] == math.inf:
        return math.inf, [], pd.DataFrame(steps)

    path, cur = [], target
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return dist[target], path[::-1], pd.DataFrame(steps)
