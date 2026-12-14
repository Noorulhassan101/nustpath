"""Correctness suite for all three algorithms: hand-solved graphs, cross-checks and NetworkX."""

import math
import random
from pathlib import Path

import pytest

from core.algorithms import ALGORITHMS
from core.bellman_ford import bellman_ford
from core.graph import Edge, Graph, parse_graph, read_graph
from tests.helpers import assert_valid_result, networkx_distances, random_graph

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"
INF = math.inf
ALL = list(ALGORITHMS.items())
IDS = list(ALGORITHMS)


# ---------- hand-solved graphs, every algorithm ----------
# (graph text, source, expected distances)
HAND_SOLVED = {
    "small-from-0": ((SAMPLES / "small.txt").read_text(), 0, [0, 3, 1, 4, 6]),
    "small-from-3": ((SAMPLES / "small.txt").read_text(), 3, [5, 8, 6, 0, 2]),
    "single-vertex": ("1 0\n", 0, [0]),
    "unreachable": ("4 2\n0 1 5\n2 3 1\n", 0, [0, 5, INF, INF]),
    "ties": ("4 4\n0 1 1\n0 2 1\n1 3 1\n2 3 1\n", 0, [0, 1, 1, 2]),
    "zero-weights": ("4 4\n0 1 0\n1 2 0\n2 3 0\n0 3 1\n", 0, [0, 0, 0, 0]),
    "self-loop-and-parallel": ("3 5\n0 1 0\n1 1 0\n1 2 7\n1 2 3\n0 0 4\n", 0, [0, 0, 3]),
    "decimal-weights": ("3 3\n0 1 0.5\n1 2 0.25\n0 2 1\n", 0, [0, 0.5, 0.75]),
    "longer-path-is-shorter": ("5 5\n0 4 10\n0 1 1\n1 2 1\n2 3 1\n3 4 1\n", 0, [0, 1, 2, 3, 4]),
    "source-in-middle": ("5 4\n0 1 1\n1 2 1\n2 3 1\n3 4 1\n", 2, [INF, INF, 0, 1, 2]),
    "seven-vertices": (
        "7 11\n0 1 7\n0 2 9\n0 5 14\n1 2 10\n1 3 15\n2 3 11\n2 5 2\n3 4 6\n4 5 9\n5 4 9\n6 0 1\n",
        0,
        [0, 7, 9, 20, 20, 11, INF],
    ),
}


@pytest.mark.parametrize("name, algorithm", ALL, ids=IDS)
@pytest.mark.parametrize("case", list(HAND_SOLVED), ids=list(HAND_SOLVED))
def test_hand_solved(name, algorithm, case):
    text, source, expected = HAND_SOLVED[case]
    g = parse_graph(text)
    r = algorithm(g, source)
    assert r.algorithm == name and r.source == source
    assert r.dist == expected
    assert not r.has_negative_cycle
    assert_valid_result(g, r)


@pytest.mark.parametrize("name, algorithm", ALL, ids=IDS)
def test_invalid_source(name, algorithm):
    g = parse_graph("2 1\n0 1 1\n")
    for bad in (2, -1):
        with pytest.raises(ValueError, match="out of range"):
            algorithm(g, bad)


# ---------- all three agree with each other and with NetworkX ----------


@pytest.mark.parametrize("n, m", [(10, 0), (10, 15), (30, 60), (50, 400), (80, 3000), (120, 240), (200, 800)])
@pytest.mark.parametrize("seed", range(5))
def test_all_three_agree_and_match_networkx(n, m, seed):
    g = random_graph(n, m, seed)
    source = seed % n
    expected = networkx_distances(g, source)
    for algorithm in ALGORITHMS.values():
        r = algorithm(g, source)
        assert r.dist == expected, r.algorithm
        assert_valid_result(g, r)


# ---------- negative weights ----------


def test_dijkstra_is_wrong_on_negative_edges_and_bellman_ford_is_right():
    """Shown deliberately: Dijkstra settles vertex 1 too early and never fixes vertex 3."""
    g = read_graph(SAMPLES / "dijkstra_fails.txt")
    correct = [0, -5, 5, -3]
    assert networkx_distances(g, 0) == correct
    assert bellman_ford(g, 0).dist == correct
    for name in ("dijkstra-heap", "dijkstra-array"):
        r = ALGORITHMS[name](g, 0)
        assert r.dist[3] == 3, name  # wrong: the true distance is -3
        assert r.dist != correct


@pytest.mark.parametrize("name", ["dijkstra-heap", "dijkstra-array"])
@pytest.mark.parametrize("sample", ["negative_edges.txt", "negative_cycle.txt", "dijkstra_fails.txt"])
def test_dijkstra_does_not_crash_on_negative_weights(name, sample):
    g = read_graph(SAMPLES / sample)
    r = ALGORITHMS[name](g, 0)
    assert len(r.dist) == g.n and not r.has_negative_cycle  # Dijkstra never detects cycles


def random_dag(n: int, m: int, seed: int) -> Graph:
    """Random graph whose edges only go from a lower to a higher vertex.

    It has no cycles, so negative weights are safe.
    """
    rnd = random.Random(seed)
    edges = []
    for _ in range(m):
        u, v = sorted(rnd.sample(range(n), 2))
        edges.append(Edge(u, v, rnd.randint(-50, 50)))
    return Graph(n, edges)


@pytest.mark.parametrize("n, m", [(10, 20), (30, 90), (60, 300)])
@pytest.mark.parametrize("seed", range(5))
def test_bellman_ford_negative_weights_without_cycles_matches_networkx(n, m, seed):
    g = random_dag(n, m, seed)
    r = bellman_ford(g, 0)
    assert not r.has_negative_cycle
    assert r.dist == networkx_distances(g, 0)
    assert_valid_result(g, r)
