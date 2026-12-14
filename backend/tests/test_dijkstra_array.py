"""Tests for Dijkstra's algorithm with an array (core.dijkstra_array) and the shared result format."""

import math
from pathlib import Path

import pytest

from core.dijkstra_array import dijkstra_array
from core.graph import Graph, parse_graph, read_graph
from tests.helpers import assert_valid_result, networkx_distances, random_graph

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"
INF = math.inf


# ---------- hand-solved graphs ----------


def test_small_sample():
    g = read_graph(SAMPLES / "small.txt")
    r = dijkstra_array(g, 0)
    assert r.dist == [0, 3, 1, 4, 6]
    assert r.pred == [None, 2, 0, 1, 3]
    assert r.path_to(4) == [0, 2, 1, 3, 4]
    assert r.algorithm == "dijkstra-array" and r.source == 0
    assert r.negative_cycle is None and not r.has_negative_cycle
    assert_valid_result(g, r)


def test_other_source():
    g = read_graph(SAMPLES / "small.txt")
    r = dijkstra_array(g, 3)
    assert r.dist == [5, 8, 6, 0, 2]
    assert r.path_to(1) == [3, 4, 0, 2, 1]
    assert_valid_result(g, r)


def test_single_vertex():
    r = dijkstra_array(parse_graph("1 0\n"), 0)
    assert r.dist == [0] and r.pred == [None] and r.path_to(0) == [0]


def test_unreachable_vertices():
    g = parse_graph("4 2\n0 1 5\n2 3 1\n")
    r = dijkstra_array(g, 0)
    assert r.dist == [0, 5, INF, INF]
    assert r.pred == [None, 0, None, None]
    assert r.path_to(2) is None
    assert_valid_result(g, r)


def test_ties_pick_smaller_vertex_deterministically():
    # Two equal routes to 3: via 1 and via 2. Vertex 1 is settled first, so 3's predecessor is 1.
    g = parse_graph("4 4\n0 1 1\n0 2 1\n1 3 1\n2 3 1\n")
    r = dijkstra_array(g, 0)
    assert r.dist == [0, 1, 1, 2]
    assert r.pred[3] == 1
    assert_valid_result(g, r)


def test_zero_weights_self_loops_parallel_edges():
    g = parse_graph("3 5\n0 1 0\n1 1 0\n1 2 7\n1 2 3\n0 0 4\n")
    r = dijkstra_array(g, 0)
    assert r.dist == [0, 0, 3]
    assert_valid_result(g, r)


def test_decimal_weights():
    g = parse_graph("3 3\n0 1 0.5\n1 2 0.25\n0 2 1\n")
    r = dijkstra_array(g, 0)
    assert r.dist == [0, 0.5, 0.75]
    assert_valid_result(g, r)


def test_invalid_source():
    g = parse_graph("2 1\n0 1 1\n")
    with pytest.raises(ValueError, match="out of range"):
        dijkstra_array(g, 2)
    with pytest.raises(ValueError):
        dijkstra_array(g, -1)


def test_path_to_invalid_vertex():
    r = dijkstra_array(parse_graph("2 1\n0 1 1\n"), 0)
    with pytest.raises(ValueError):
        r.path_to(5)


def test_negative_weights_still_runs():
    """Dijkstra isn't valid on negative weights, but it must not crash; warning is the caller's job."""
    g = read_graph(SAMPLES / "negative_edges.txt")
    r = dijkstra_array(g, 0)
    assert len(r.dist) == g.n


# ---------- comparison with NetworkX on random graphs ----------


@pytest.mark.parametrize("n, m", [(10, 0), (10, 15), (30, 60), (50, 400), (80, 3000), (120, 240)])
@pytest.mark.parametrize("seed", range(5))
def test_matches_networkx(n, m, seed):
    g = random_graph(n, m, seed)
    source = seed % n
    r = dijkstra_array(g, source)
    assert r.dist == networkx_distances(g, source)
    assert_valid_result(g, r)


# ---------- derived operation counts ----------


def instrumented_counts(graph: Graph, source: int) -> dict:
    """Reference implementation that counts inside the loops. Used only to check the derived counts."""
    n, adj = graph.n, graph.adj
    dist = [INF] * n
    settled = [False] * n
    dist[source] = 0
    scans = relaxations = 0
    for _ in range(n):
        u, best = -1, INF
        for i in range(n):
            scans += 1
            if not settled[i] and dist[i] < best:
                best, u = dist[i], i
        if u == -1:
            break
        settled[u] = True
        for v, w in adj[u]:
            relaxations += 1
            if best + w < dist[v]:
                dist[v] = best + w
    return {"scans": scans, "relaxations": relaxations}


@pytest.mark.parametrize(
    "n, m, seed", [(1, 0, 0), (5, 0, 1), (10, 30, 2), (40, 100, 3), (60, 1500, 4), (100, 150, 5)]
)
def test_derived_counts_match_instrumented(n, m, seed):
    g = random_graph(n, m, seed)
    assert dijkstra_array(g, 0).counts == instrumented_counts(g, 0)


def test_counts_on_small_sample():
    r = dijkstra_array(read_graph(SAMPLES / "small.txt"), 0)
    assert r.counts == {"scans": 25, "relaxations": 7}  # all 5 settled: 5 passes x 5 cells; every edge once


def test_counts_with_unreachable_vertices():
    r = dijkstra_array(parse_graph("4 2\n0 1 5\n2 3 1\n"), 0)
    assert r.counts == {
        "scans": 12,
        "relaxations": 1,
    }  # 2 settled + 1 empty pass, x 4 cells; only 0->1 relaxed
