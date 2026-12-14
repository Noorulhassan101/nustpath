"""Traced copies of the three algorithms, for the website's step-by-step animations.

The real algorithms (``dijkstra_heap``, ``dijkstra_array``, ``bellman_ford``) contain no tracing code, so
benchmarks are unaffected. These copies follow exactly the same steps and additionally record what changed.
Tests check that each copy returns results identical to its real algorithm.

Trace format (``result.trace``): a list of steps, starting from the initial state
``dist = [inf, ..., 0 at source, ..., inf]`` and ``pred = [None, ...]``.

    Dijkstra (both versions), one step per settled vertex:
        {"step": 1, "settled": 0, "changes": [[2, 1, 0], [1, 4, 0]]}
    Bellman-Ford, one step per round over the edge list:
        {"step": 1, "round": 1, "changes": [[1, 4, 0], [2, 1, 0]]}
    Bellman-Ford detection round (only if it ran):
        {"step": 5, "round": 5, "detection": true, "changes": [], "negative_cycle": [1, 2, 3] or null}

Each change is ``[vertex, new_distance, new_predecessor]``, in the order it happened; applying them in order
to the initial state reproduces the algorithm's state after that step. Traces are limited to graphs of at most
``TRACE_MAX_VERTICES`` vertices.
"""

from __future__ import annotations

from collections.abc import Callable
from heapq import heappop, heappush

from core import bellman_ford as bf_module
from core import dijkstra_array as array_module
from core import dijkstra_heap as heap_module
from core.graph import Graph
from core.result import INF, SSSPResult

TRACE_MAX_VERTICES = 200


def _check(graph: Graph, source: int) -> None:
    n = graph.n
    if n > TRACE_MAX_VERTICES:
        raise ValueError(f"graph has {n} vertices; step traces are limited to {TRACE_MAX_VERTICES} vertices")
    if not 0 <= source < n:
        raise ValueError(f"source vertex {source} is out of range (graph has {n} vertices: 0 to {n - 1})")


def trace_dijkstra_heap(graph: Graph, source: int = 0) -> SSSPResult:
    _check(graph, source)
    n, adj = graph.n, graph.adj
    dist: list = [INF] * n
    pred: list[int | None] = [None] * n
    settled = [False] * n
    dist[source] = 0
    heap = [(0, source)]
    pushes, pops = 1, 0
    steps: list[dict] = []

    while heap:
        d, u = heappop(heap)
        pops += 1
        if settled[u]:
            continue
        settled[u] = True
        changes = []
        for v, w in adj[u]:
            candidate = d + w
            if candidate < dist[v]:
                dist[v] = candidate
                pred[v] = u
                heappush(heap, (candidate, v))
                pushes += 1
                changes.append([v, candidate, u])
        steps.append({"step": len(steps) + 1, "settled": u, "changes": changes})

    counts = {
        "relaxations": sum(len(adj[u]) for u in range(n) if settled[u]),
        "heap_pushes": pushes,
        "heap_pops": pops,
    }
    return SSSPResult(heap_module.NAME, source, dist, pred, counts, trace=steps)


def trace_dijkstra_array(graph: Graph, source: int = 0) -> SSSPResult:
    _check(graph, source)
    n, adj = graph.n, graph.adj
    dist: list = [INF] * n
    pred: list[int | None] = [None] * n
    settled = [False] * n
    dist[source] = 0
    settled_count = 0
    steps: list[dict] = []

    for _ in range(n):
        u, best = -1, INF
        for i in range(n):
            if not settled[i] and dist[i] < best:
                best, u = dist[i], i
        if u == -1:
            break
        settled[u] = True
        settled_count += 1
        changes = []
        for v, w in adj[u]:
            candidate = best + w
            if candidate < dist[v]:
                dist[v] = candidate
                pred[v] = u
                changes.append([v, candidate, u])
        steps.append({"step": len(steps) + 1, "settled": u, "changes": changes})

    counts = {
        "scans": n * (settled_count + (1 if settled_count < n else 0)),
        "relaxations": sum(len(adj[u]) for u in range(n) if settled[u]),
    }
    return SSSPResult(array_module.NAME, source, dist, pred, counts, trace=steps)


def trace_bellman_ford(graph: Graph, source: int = 0) -> SSSPResult:
    _check(graph, source)
    n, m = graph.n, graph.m
    edges = [(e.u, e.v, e.w) for e in graph.edges]
    dist: list = [INF] * n
    pred: list[int | None] = [None] * n
    dist[source] = 0
    steps: list[dict] = []

    rounds = 0
    changed = True
    for _ in range(n - 1):
        rounds += 1
        changes = []
        for u, v, w in edges:
            du = dist[u]
            if du != INF and du + w < dist[v]:
                dist[v] = du + w
                pred[v] = u
                changes.append([v, du + w, u])
        changed = bool(changes)
        steps.append({"step": len(steps) + 1, "round": rounds, "changes": changes})
        if not changed:
            break
    relaxations = rounds * m

    negative_cycle = None
    if changed:
        rounds += 1
        for i, (u, v, w) in enumerate(edges):
            du = dist[u]
            if du != INF and du + w < dist[v]:
                relaxations += i + 1
                pred[v] = u
                negative_cycle = bf_module._recover_cycle(pred, v, n)
                break
        else:
            relaxations += m
        steps.append(
            {
                "step": len(steps) + 1,
                "round": rounds,
                "detection": True,
                "changes": [],
                "negative_cycle": negative_cycle,
            }
        )

    counts = {"relaxations": relaxations, "rounds": rounds}
    return SSSPResult(bf_module.NAME, source, dist, pred, counts, negative_cycle, trace=steps)


TRACED: dict[str, Callable[[Graph, int], SSSPResult]] = {
    heap_module.NAME: trace_dijkstra_heap,
    array_module.NAME: trace_dijkstra_array,
    bf_module.NAME: trace_bellman_ford,
}
