"""Dijkstra's algorithm with a plain array: O(V^2) time, O(V) extra space.

Pseudocode
----------
    dist[v] = inf for all v;  dist[s] = 0;  settled[v] = false for all v
    repeat:
        u = the unsettled vertex with the smallest dist      # full scan of the array: V cells
        if no such u or dist[u] = inf: stop                  # everything left is unreachable
        settled[u] = true
        for each edge (u, v, w):                             # relax every edge leaving u
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w;  pred[v] = u

Operation counts (derived, not counted in the loops)
----------------------------------------------------
Counting inside the hot loops would slow the timings and distort the comparison with the heap version,
so the counts are computed after the run from facts the run already knows:

- ``scans``: cells examined while looking for the closest vertex. Every pass scans all V cells, and there is
  one pass per settled vertex plus one final pass that finds nothing (unless every vertex was settled).
  So ``scans = V * (settled + (1 if settled < V else 0))`` and at most ``V^2``.
- ``relaxations``: edges examined. Each settled vertex relaxes each of its outgoing edges exactly once,
  so ``relaxations = sum of out-degrees of settled vertices`` and at most ``E``.

Together these give the O(V^2 + E) = O(V^2) bound.

Ties are broken by the smaller vertex number (strict ``<`` in the scan), so results are deterministic.
On negative weights the algorithm still runs but its answer can be wrong;
the caller is responsible for warning.
"""

from __future__ import annotations

from core.graph import Graph
from core.result import INF, SSSPResult

NAME = "dijkstra-array"


def dijkstra_array(graph: Graph, source: int = 0) -> SSSPResult:
    n = graph.n
    if not 0 <= source < n:
        raise ValueError(f"source vertex {source} is out of range (graph has {n} vertices: 0 to {n - 1})")

    adj = graph.adj
    dist: list = [INF] * n
    pred: list[int | None] = [None] * n
    settled = [False] * n
    dist[source] = 0
    settled_count = 0

    for _ in range(n):
        u = -1
        best = INF
        for i in range(n):  # scan the whole array for the closest unsettled vertex
            if not settled[i] and dist[i] < best:
                best = dist[i]
                u = i
        if u == -1:  # no reachable unsettled vertex left
            break
        settled[u] = True
        settled_count += 1
        for v, w in adj[u]:  # relax outgoing edges
            candidate = best + w
            if candidate < dist[v]:
                dist[v] = candidate
                pred[v] = u

    final_pass = 1 if settled_count < n else 0
    counts = {
        "scans": n * (settled_count + final_pass),
        "relaxations": sum(len(adj[u]) for u in range(n) if settled[u]),
    }
    return SSSPResult(algorithm=NAME, source=source, dist=dist, pred=pred, counts=counts)
