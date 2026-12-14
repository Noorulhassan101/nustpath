"""Dijkstra's algorithm with a binary heap: O((V + E) log V) time, O(V + E) extra space.

Pseudocode
----------
    dist[v] = inf for all v;  dist[s] = 0;  heap = [(0, s)]
    while heap is not empty:
        (d, u) = pop the smallest entry from heap
        if u is already settled: continue          # outdated entry (lazy deletion)
        settled[u] = true
        for each edge (u, v, w):
            if d + w < dist[v]:
                dist[v] = d + w;  pred[v] = u
                push (dist[v], v) onto heap         # no decrease-key: push a new entry instead

Lazy deletion
-------------
Python's ``heapq`` has no decrease-key. Instead, every improvement pushes a new entry, and outdated
entries are skipped when popped. The heap can then hold up to E + 1 entries, so each operation costs
O(log E) = O(log V^2) = O(2 log V) = O(log V); the bound is unchanged.

Operation counts
----------------
- ``heap_pushes`` and ``heap_pops`` are counted where they happen. Each increment sits next to a heap
  operation that already costs O(log V), so the counting overhead is negligible.
- ``relaxations`` is derived after the run (as in the array version): each settled vertex relaxes each
  outgoing edge once, so ``relaxations = sum of out-degrees of settled vertices``.

Ties are broken by the smaller vertex number, because heap entries are ``(distance, vertex)`` tuples.
On negative weights the algorithm still runs but its answer can be wrong;
the caller is responsible for warning.
"""

from __future__ import annotations

from heapq import heappop, heappush

from core.graph import Graph
from core.result import INF, SSSPResult

NAME = "dijkstra-heap"


def dijkstra_heap(graph: Graph, source: int = 0) -> SSSPResult:
    n = graph.n
    if not 0 <= source < n:
        raise ValueError(f"source vertex {source} is out of range (graph has {n} vertices: 0 to {n - 1})")

    adj = graph.adj
    dist: list = [INF] * n
    pred: list[int | None] = [None] * n
    settled = [False] * n
    dist[source] = 0
    heap = [(0, source)]
    pushes, pops = 1, 0

    while heap:
        d, u = heappop(heap)
        pops += 1
        if settled[u]:  # outdated entry: u was already settled with a smaller distance
            continue
        settled[u] = True
        for v, w in adj[u]:
            candidate = d + w
            if candidate < dist[v]:
                dist[v] = candidate
                pred[v] = u
                heappush(heap, (candidate, v))
                pushes += 1

    counts = {
        "relaxations": sum(len(adj[u]) for u in range(n) if settled[u]),
        "heap_pushes": pushes,
        "heap_pops": pops,
    }
    return SSSPResult(algorithm=NAME, source=source, dist=dist, pred=pred, counts=counts)
