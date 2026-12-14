"""Random graph generators for the experiments. Every generator is deterministic for a given seed.

Families
--------
- ``sparse``:          about 4 edges per vertex; a random tree from vertex 0 first, so every vertex
                       is reachable.
- ``dense``:           each ordered pair (u, v), u != v, is an edge with probability ``density``.
- ``negative_edges``:  a sparse graph reweighted with random potentials, w'(u, v) = w + p(u) - p(v).
                       Every cycle keeps its original (positive) total, so there is no negative cycle,
                       but many edges become negative.
- ``negative_cycle``:  a sparse graph plus one planted 3-vertex cycle with total weight -3.
- ``adverse``:         a path 0 -> 1 -> ... -> n-1 of weight-1 edges listed in reverse order, plus extra
                       edges heavy enough (>= n) never to shortcut it. Bellman-Ford needs all V - 1 rounds.

Non-negative weights are integers from 1 to 100.
"""

from __future__ import annotations

import random

from core.graph import Edge, Graph

MIN_W, MAX_W = 1, 100
EDGES_PER_VERTEX = 4
POTENTIAL_MAX = 100


def _tree_edges(n: int, r: random.Random) -> list[tuple[int, int]]:
    """Directed random tree rooted at 0: every vertex is reachable from vertex 0."""
    order = list(range(1, n))
    r.shuffle(order)
    placed = [0]
    pairs = []
    for v in order:
        pairs.append((r.choice(placed), v))
        placed.append(v)
    return pairs


def _sparse_pairs(n: int, m: int, r: random.Random) -> list[tuple[int, int]]:
    """m distinct (u, v) pairs, u != v, containing a spanning tree from 0."""
    max_pairs = n * (n - 1)
    m = min(m, max_pairs)
    pairs = _tree_edges(n, r)
    seen = set(pairs)
    while len(pairs) < m:
        u, v = r.randrange(n), r.randrange(n)
        if u != v and (u, v) not in seen:
            seen.add((u, v))
            pairs.append((u, v))
    r.shuffle(pairs)  # edge order matters to Bellman-Ford; keep it random
    return pairs


def sparse(n: int, seed: int, edges_per_vertex: int = EDGES_PER_VERTEX) -> Graph:
    r = random.Random(seed)
    pairs = _sparse_pairs(n, edges_per_vertex * n, r)
    return Graph(n, [Edge(u, v, r.randint(MIN_W, MAX_W)) for u, v in pairs])


def dense(n: int, seed: int, density: float = 0.5) -> Graph:
    if not 0 < density <= 1:
        raise ValueError(f"density must be in (0, 1], got {density}")
    r = random.Random(seed)
    rand, randint = r.random, r.randint
    edges = [
        Edge(u, v, randint(MIN_W, MAX_W))
        for u in range(n)
        for v in range(n)
        if u != v and (density == 1 or rand() < density)
    ]
    return Graph(n, edges)


def negative_edges(n: int, seed: int) -> Graph:
    base = sparse(n, seed)
    r = random.Random(seed + 1_000_003)
    potential = [r.randint(0, POTENTIAL_MAX) for _ in range(n)]
    return Graph(n, [Edge(e.u, e.v, e.w + potential[e.u] - potential[e.v]) for e in base.edges])


def negative_cycle(n: int, seed: int) -> tuple[Graph, list[int]]:
    """Returns the graph and the planted cycle's vertices (in edge order)."""
    if n < 3:
        raise ValueError("a negative cycle needs at least 3 vertices")
    base = sparse(n, seed)
    r = random.Random(seed + 2_000_003)
    a, b, c = r.sample(range(n), 3)
    cycle = [Edge(a, b, 1), Edge(b, c, 1), Edge(c, a, -5)]  # total -3
    return Graph(n, base.edges + cycle), [a, b, c]


def adverse(n: int, seed: int, edges_per_vertex: int = EDGES_PER_VERTEX) -> Graph:
    r = random.Random(seed)
    path = [Edge(i, i + 1, 1) for i in range(n - 1)]
    path_pairs = {(e.u, e.v) for e in path}
    extra_count = min(edges_per_vertex * n, n * (n - 1)) - len(path)
    extra, seen = [], set(path_pairs)
    while len(extra) < extra_count:
        u, v = r.randrange(n), r.randrange(n)
        if u != v and (u, v) not in seen:
            seen.add((u, v))
            extra.append(Edge(u, v, r.randint(n, n + MAX_W)))  # >= n: longer than any path distance
    return Graph(n, extra + path[::-1])  # path edges last and reversed: one more vertex fixed per round


FAMILIES = ("sparse", "dense", "negative_edges", "negative_cycle", "adverse")


def generate(family: str, n: int, seed: int, density: float = 0.5) -> Graph:
    """Build a graph of the named family (the planted cycle's vertices are dropped for negative_cycle)."""
    if family == "sparse":
        return sparse(n, seed)
    if family == "dense":
        return dense(n, seed, density)
    if family == "negative_edges":
        return negative_edges(n, seed)
    if family == "negative_cycle":
        return negative_cycle(n, seed)[0]
    if family == "adverse":
        return adverse(n, seed)
    raise ValueError(f"unknown family {family!r}; choose from {', '.join(FAMILIES)}")
