"""Tests specific to Bellman-Ford: early stop, worst-case rounds, negative cycles, operation counts."""

from pathlib import Path

import pytest

from core.bellman_ford import bellman_ford
from core.graph import Edge, Graph, parse_graph, read_graph
from core.result import INF
from tests.helpers import assert_valid_result, random_graph

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def assert_real_negative_cycle(graph: Graph, cycle: list[int]) -> None:
    """The reported cycle uses real edges, returns to its start and has negative total weight."""
    cheapest = {}
    for e in graph.edges:
        cheapest[(e.u, e.v)] = min(e.w, cheapest.get((e.u, e.v), INF))
    closed = cycle + cycle[:1]
    assert len(set(cycle)) == len(cycle)
    total = sum(cheapest[(a, b)] for a, b in zip(closed, closed[1:], strict=False))
    assert total < 0


# ---------- negative cycles ----------


def test_sample_negative_cycle_detected():
    g = read_graph(SAMPLES / "negative_cycle.txt")
    r = bellman_ford(g, 0)
    assert r.has_negative_cycle
    assert sorted(r.negative_cycle) == [1, 2, 3]
    assert_real_negative_cycle(g, r.negative_cycle)
    with pytest.raises(ValueError, match="negative cycle"):
        r.path_to(1)


def test_negative_self_loop_on_single_vertex():
    r = bellman_ford(parse_graph("1 1\n0 0 -1\n"), 0)
    assert r.negative_cycle == [0]


def test_negative_two_way_edge_is_a_cycle():
    """Why the campus delivery variant only puts negative costs on one-way legs."""
    g = parse_graph("3 3\n0 1 1\n1 2 -2\n2 1 -2\n")
    r = bellman_ford(g, 0)
    assert sorted(r.negative_cycle) == [1, 2]
    assert_real_negative_cycle(g, r.negative_cycle)


def test_unreachable_negative_cycle_is_ignored():
    g = parse_graph("5 4\n0 1 3\n2 3 1\n3 4 -5\n4 2 1\n")
    r = bellman_ford(g, 0)
    assert not r.has_negative_cycle
    assert r.dist == [0, 3, INF, INF, INF]


def test_zero_weight_cycle_is_not_negative():
    g = parse_graph("3 3\n0 1 1\n1 2 -1\n2 1 1\n")
    r = bellman_ford(g, 0)
    assert not r.has_negative_cycle
    assert r.dist == [0, 1, 0]


@pytest.mark.parametrize("seed", range(10))
def test_random_graphs_with_planted_negative_cycle(seed):
    g = random_graph(40, 120, seed)
    cycle_edges = [Edge(0, 1, 1), Edge(1, 2, 1), Edge(2, 3, 1), Edge(3, 1, -5)]  # 1 -> 2 -> 3 -> 1 = -3
    g = Graph(g.n, g.edges + cycle_edges)
    r = bellman_ford(g, 0)
    assert r.has_negative_cycle
    assert_real_negative_cycle(g, r.negative_cycle)


# ---------- early stop and worst case ----------


def test_early_stop_after_one_useful_round():
    # Edges listed in path order: one round finds everything, the second sees no change and stops.
    g = parse_graph("5 4\n0 1 1\n1 2 1\n2 3 1\n3 4 1\n")
    r = bellman_ford(g, 0)
    assert r.dist == [0, 1, 2, 3, 4]
    assert r.counts == {"relaxations": 8, "rounds": 2}


def test_adverse_ordering_needs_all_rounds():
    # The same path with edges listed backwards: each round fixes only one more vertex,
    # so all V - 1 = 4 rounds are needed, plus the detection round.
    g = parse_graph("5 4\n3 4 1\n2 3 1\n1 2 1\n0 1 1\n")
    r = bellman_ford(g, 0)
    assert r.dist == [0, 1, 2, 3, 4]
    assert r.counts == {"relaxations": 20, "rounds": 5}  # 4 rounds + detection, 4 edges each
    assert_valid_result(g, r)


def test_no_edges():
    r = bellman_ford(parse_graph("3 0\n"), 1)
    assert r.dist == [INF, 0, INF]
    assert r.counts == {"relaxations": 0, "rounds": 1}


# ---------- derived counts ----------


def instrumented_counts(graph: Graph, source: int) -> dict:
    """Reference that counts every examined edge inside the loops."""
    n = graph.n
    dist = [INF] * n
    dist[source] = 0
    rounds = relaxations = 0
    changed = True
    for _ in range(n - 1):
        rounds += 1
        changed = False
        for e in graph.edges:
            relaxations += 1
            if dist[e.u] != INF and dist[e.u] + e.w < dist[e.v]:
                dist[e.v] = dist[e.u] + e.w
                changed = True
        if not changed:
            break
    if changed:
        rounds += 1
        for e in graph.edges:
            relaxations += 1
            if dist[e.u] != INF and dist[e.u] + e.w < dist[e.v]:
                break
    return {"relaxations": relaxations, "rounds": rounds}


@pytest.mark.parametrize("n, m, seed", [(1, 0, 0), (5, 0, 1), (10, 30, 2), (40, 100, 3), (60, 600, 4)])
def test_counts_match_instrumented(n, m, seed):
    g = random_graph(n, m, seed)
    assert bellman_ford(g, 0).counts == instrumented_counts(g, 0)


def test_counts_match_instrumented_with_negative_cycle():
    g = read_graph(SAMPLES / "negative_cycle.txt")
    assert bellman_ford(g, 0).counts == instrumented_counts(g, 0)
