"""Traced copies must match the real algorithms exactly, and their traces must replay to the final state."""

import json
from pathlib import Path

import pytest

from core.algorithms import ALGORITHMS
from core.graph import Edge, Graph, parse_graph, read_graph
from core.result import INF
from core.trace import TRACE_MAX_VERTICES, TRACED
from tests.helpers import random_graph

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"
NAMES = list(ALGORITHMS)


def replay(n: int, source: int, steps: list[dict]):
    """What the website's player does: apply each step's changes to the initial state."""
    dist = [INF] * n
    pred = [None] * n
    dist[source] = 0
    for step in steps:
        for v, d, p in step["changes"]:
            dist[v], pred[v] = d, p
    return dist, pred


def graphs():
    yield "small", read_graph(SAMPLES / "small.txt")
    yield "dijkstra_fails", read_graph(SAMPLES / "dijkstra_fails.txt")
    yield "negative_edges", read_graph(SAMPLES / "negative_edges.txt")
    yield "single", parse_graph("1 0\n")
    yield "unreachable", parse_graph("4 2\n0 1 5\n2 3 1\n")
    for seed in range(8):
        yield f"random-sparse-{seed}", random_graph(60, 150, seed)
        yield f"random-dense-{seed}", random_graph(40, 1200, seed)


GRAPHS = list(graphs())


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("label, graph", GRAPHS, ids=[g[0] for g in GRAPHS])
def test_traced_copy_matches_real_algorithm(name, label, graph):
    real = ALGORITHMS[name](graph, 0)
    traced = TRACED[name](graph, 0)
    assert traced.algorithm == real.algorithm
    assert traced.dist == real.dist
    assert traced.pred == real.pred
    assert traced.counts == real.counts
    assert traced.negative_cycle == real.negative_cycle
    assert real.trace is None and traced.trace is not None


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("label, graph", GRAPHS, ids=[g[0] for g in GRAPHS])
def test_replaying_trace_reproduces_final_state(name, label, graph):
    r = TRACED[name](graph, 0)
    dist, pred = replay(graph.n, 0, r.trace)
    assert dist == r.dist
    assert pred == r.pred


@pytest.mark.parametrize("name", ["dijkstra-heap", "dijkstra-array"])
def test_dijkstra_one_step_per_settled_vertex(name):
    r = TRACED[name](read_graph(SAMPLES / "small.txt"), 0)
    assert [s["settled"] for s in r.trace] == [0, 2, 1, 3, 4]  # settled in order of distance
    assert [s["step"] for s in r.trace] == [1, 2, 3, 4, 5]
    assert r.trace[0]["changes"] == [[1, 4, 0], [2, 1, 0]]
    assert r.trace[1]["changes"] == [[1, 3, 2], [3, 6, 2]]


def test_dijkstra_trace_stops_at_unreachable():
    r = TRACED["dijkstra-heap"](parse_graph("4 2\n0 1 5\n2 3 1\n"), 0)
    assert [s["settled"] for s in r.trace] == [0, 1]


def test_bellman_ford_one_step_per_round():
    r = TRACED["bellman-ford"](parse_graph("5 4\n3 4 1\n2 3 1\n1 2 1\n0 1 1\n"), 0)  # adverse order
    rounds = [s for s in r.trace if not s.get("detection")]
    assert [len(s["changes"]) for s in rounds] == [1, 1, 1, 1]  # one more vertex fixed per round
    assert r.trace[-1] == {"step": 5, "round": 5, "detection": True, "changes": [], "negative_cycle": None}


def test_bellman_ford_early_stop_has_no_detection_step():
    r = TRACED["bellman-ford"](read_graph(SAMPLES / "small.txt"), 0)
    assert not any(s.get("detection") for s in r.trace)
    assert r.trace[-1]["changes"] == []  # the round that saw no change


def test_bellman_ford_trace_reports_negative_cycle():
    g = read_graph(SAMPLES / "negative_cycle.txt")
    r = TRACED["bellman-ford"](g, 0)
    last = r.trace[-1]
    assert last["detection"] is True
    assert sorted(last["negative_cycle"]) == [1, 2, 3]
    assert last["negative_cycle"] == r.negative_cycle


@pytest.mark.parametrize("name", NAMES)
def test_trace_size_limit(name):
    n = TRACE_MAX_VERTICES + 1
    big = Graph(n, [Edge(i, i + 1, 1) for i in range(n - 1)])
    with pytest.raises(ValueError, match="limited to 200 vertices"):
        TRACED[name](big, 0)
    ok = Graph(TRACE_MAX_VERTICES, [Edge(i, i + 1, 1) for i in range(TRACE_MAX_VERTICES - 1)])
    assert len(TRACED[name](ok, 0).trace) >= 1


@pytest.mark.parametrize("name", NAMES)
def test_invalid_source(name):
    with pytest.raises(ValueError, match="out of range"):
        TRACED[name](parse_graph("2 1\n0 1 1\n"), 5)


@pytest.mark.parametrize("name", NAMES)
def test_trace_is_valid_json(name):
    """The website receives traces as JSON: no Infinity/NaN may appear in a trace."""
    r = TRACED[name](random_graph(150, 600, 1), 0)
    text = json.dumps(r.trace, allow_nan=False)
    assert len(text) < 100_000
