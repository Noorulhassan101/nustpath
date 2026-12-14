"""Tests for the graph generators, the benchmark harness, the experiment runner and the plots."""

import csv
import json
from pathlib import Path

import pytest

from benchmarks import generators
from benchmarks.generate import main as generate_main
from benchmarks.harness import check, measure
from benchmarks.plots import draw_all
from benchmarks.run import CSV_FIELDS, QUICK_PLAN, run_plan, save
from core.bellman_ford import bellman_ford
from core.dijkstra_heap import dijkstra_heap
from core.graph import format_graph, parse_graph, read_graph
from core.result import INF
from tests.helpers import networkx_distances

# ---------- generators ----------


@pytest.mark.parametrize("n", [1, 2, 5, 100, 400])
def test_sparse_size_reachability_and_weights(n):
    g = generators.sparse(n, seed=3)
    assert g.m == min(4 * n, n * (n - 1))
    assert all(1 <= e.w <= 100 and e.u != e.v for e in g.edges)
    assert len({(e.u, e.v) for e in g.edges}) == g.m  # no duplicate edges
    assert INF not in dijkstra_heap(g, 0).dist  # every vertex reachable from 0


@pytest.mark.parametrize("density", [0.01, 0.25, 0.5, 1.0])
def test_dense_density(density):
    n = 120
    g = generators.dense(n, seed=4, density=density)
    expected = density * n * (n - 1)
    assert abs(g.m - expected) <= max(3 * expected**0.5, 5)
    assert all(e.u != e.v and 1 <= e.w <= 100 for e in g.edges)


def test_dense_invalid_density():
    with pytest.raises(ValueError):
        generators.dense(10, seed=1, density=0)


def test_negative_edges_have_negatives_but_no_negative_cycle():
    g = generators.negative_edges(300, seed=5)
    assert sum(e.w < 0 for e in g.edges) > g.m // 10
    r = bellman_ford(g, 0)
    assert not r.has_negative_cycle
    assert r.dist == networkx_distances(g, 0)
    # Every cycle keeps its original total: a 2-cycle u->v->u has the same weight sum as in the base graph.
    base = {(e.u, e.v): e.w for e in generators.sparse(300, seed=5).edges}
    shifted = {(e.u, e.v): e.w for e in g.edges}
    for (u, v), w in base.items():
        if (v, u) in base:
            assert shifted[(u, v)] + shifted[(v, u)] == w + base[(v, u)]


def test_negative_cycle_is_detected():
    g, planted = generators.negative_cycle(200, seed=6)
    r = bellman_ford(g, 0)
    assert r.has_negative_cycle
    assert len(r.negative_cycle) >= 1


def test_negative_cycle_needs_three_vertices():
    with pytest.raises(ValueError):
        generators.negative_cycle(2, seed=1)


@pytest.mark.parametrize("n", [5, 50, 300])
def test_adverse_forces_all_rounds(n):
    g = generators.adverse(n, seed=7)
    r = bellman_ford(g, 0)
    assert r.dist == list(range(n))  # the weight-1 path is always shortest
    assert r.counts["rounds"] == n  # n - 1 relaxation rounds + the detection round


@pytest.mark.parametrize("family", generators.FAMILIES)
def test_generators_are_deterministic(family):
    a = generators.generate(family, 80, seed=11)
    b = generators.generate(family, 80, seed=11)
    c = generators.generate(family, 80, seed=12)
    assert a.edges == b.edges
    assert a.edges != c.edges


def test_unknown_family():
    with pytest.raises(ValueError, match="unknown family"):
        generators.generate("tree", 10, 1)


def test_format_graph_round_trips():
    g = generators.negative_edges(40, seed=2)
    again = parse_graph(format_graph(g, comment="hello\nworld"))
    assert again.n == g.n and again.edges == g.edges


def test_generate_command_writes_a_readable_file(tmp_path, capsys):
    out = tmp_path / "g.txt"
    assert (
        generate_main(["--family", "dense", "--vertices", "30", "--density", "0.2", "--output", str(out)])
        == 0
    )
    g = read_graph(out)
    assert g.n == 30
    assert out.read_text().startswith("# dense graph, 30 vertices, seed 1, density 0.2")
    assert "Wrote" in capsys.readouterr().out


# ---------- harness ----------


def test_measure_ok_on_sparse():
    g = generators.sparse(60, seed=1)
    m = measure("dijkstra-array", g, dijkstra_heap(g, 0), reps=3, warmups=1)
    assert m.status == "ok" and m.runs == 3
    assert m.min_ms <= m.median_ms <= m.max_ms
    assert m.peak_memory_kb > 0
    assert set(m.counts) == {"scans", "relaxations"}


def test_measure_flags_dijkstra_wrong_answer():
    g = read_graph(Path(__file__).resolve().parent.parent / "data" / "samples" / "dijkstra_fails.txt")
    m = measure("dijkstra-heap", g, bellman_ford(g, 0), reps=1, warmups=0)
    assert m.status == "wrong_answer"


def test_measure_over_limit():
    g = generators.sparse(200, seed=1)
    m = measure("bellman-ford", g, dijkstra_heap(g, 0), reps=3, warmups=0, time_limit_s=0.0)
    assert m.status == "over_limit" and m.median_ms is None


def test_check_missed_negative_cycle():
    g, _ = generators.negative_cycle(30, seed=1)
    ref = bellman_ford(g, 0)
    assert check(dijkstra_heap(g, 0), ref) == "wrong_answer"
    assert check(ref, ref) == "ok"


# ---------- runner and plots ----------


def test_quick_plan_end_to_end(tmp_path):
    rows = run_plan(QUICK_PLAN, reps=2, warmups=0, time_limit_s=60, log=lambda *_: None)
    families = {r["family"] for r in rows}
    assert families == set(QUICK_PLAN)
    assert len(rows) == 3 * sum(len(v) for v in QUICK_PLAN.values())

    def status(family, algorithm):
        return {r["status"] for r in rows if r["family"] == family and r["algorithm"] == algorithm}

    for family in ("sparse", "dense", "density_sweep", "adverse"):
        for algorithm in ("dijkstra-heap", "dijkstra-array", "bellman-ford"):
            assert status(family, algorithm) == {"ok"}, (family, algorithm)
    assert status("negative_cycle", "bellman-ford") == {"ok"}
    assert status("negative_cycle", "dijkstra-heap") == {"wrong_answer"}  # cycles are never detected

    save(rows, {"note": "test"}, tmp_path)
    with open(tmp_path / "results.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == CSV_FIELDS
        assert len(list(reader)) == len(rows)
    data = json.loads((tmp_path / "results.json").read_text())
    assert data["environment"] == {"note": "test"} and len(data["results"]) == len(rows)

    plots = draw_all(tmp_path / "results.json", tmp_path / "plots")
    assert len(plots) == 8
    assert all(p.stat().st_size > 1000 for p in plots)
