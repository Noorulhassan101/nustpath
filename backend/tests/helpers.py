"""Shared checks for shortest-path results, reused by every algorithm's tests."""

from __future__ import annotations

import math
import random

import networkx as nx

from core.graph import Edge, Graph
from core.result import SSSPResult


def random_graph(n: int, m: int, seed: int, max_w: int = 100, min_w: int = 0) -> Graph:
    """A random directed graph with integer weights (self-loops and parallel edges possible)."""
    r = random.Random(seed)
    edges = [Edge(r.randrange(n), r.randrange(n), r.randint(min_w, max_w)) for _ in range(m)]
    return Graph(n, edges)


def networkx_distances(graph: Graph, source: int) -> list[float]:
    """Reference distances from NetworkX (math.inf for unreachable vertices)."""
    h = nx.MultiDiGraph()
    h.add_nodes_from(range(graph.n))
    h.add_weighted_edges_from((e.u, e.v, e.w) for e in graph.edges)
    lengths = nx.single_source_bellman_ford_path_length(h, source)
    return [lengths.get(v, math.inf) for v in range(graph.n)]


def assert_valid_result(graph: Graph, result: SSSPResult) -> None:
    """Checks that must hold for any correct shortest-path result on a graph without negative cycles.

    1. The source has distance 0 and no predecessor.
    2. No edge can still be relaxed: dist[v] <= dist[u] + w for every edge (u, v, w).
    3. Every reachable vertex's path is re-walked: it starts at the source, uses real edges, and its
       length re-added equals dist[v].
    4. Unreachable vertices have infinite distance and no predecessor.
    """
    n, s, dist = graph.n, result.source, result.dist
    assert len(dist) == n and len(result.pred) == n
    assert dist[s] == 0 and result.pred[s] is None

    for e in graph.edges:
        assert dist[e.v] <= dist[e.u] + e.w, f"edge {e} can still be relaxed"

    cheapest = {}
    for e in graph.edges:
        cheapest[(e.u, e.v)] = min(e.w, cheapest.get((e.u, e.v), math.inf))

    for v in range(n):
        if dist[v] == math.inf:
            assert result.pred[v] is None
            assert result.path_to(v) is None
            continue
        path = result.path_to(v)
        assert path[0] == s and path[-1] == v
        assert len(set(path)) == len(path), f"path to {v} repeats a vertex"
        length = sum(cheapest[(a, b)] for a, b in zip(path, path[1:], strict=False))  # consecutive pairs
        assert math.isclose(length, dist[v], abs_tol=1e-9), (
            f"path to {v} sums to {length}, dist says {dist[v]}"
        )
