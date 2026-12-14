"""Checks on the campus graph files (data/campus) and the build that produces them."""

import csv
import math
from pathlib import Path

import pytest

from campus import build
from campus.curation import SMALL_GRAPH_PLACES
from campus.entrances import ENTRANCES
from campus.manual_paths import MANUAL_LINKS, MANUAL_PATHS
from cli.run_algorithm import main as cli_main
from core.algorithms import ALGORITHMS
from core.bellman_ford import bellman_ford
from core.dijkstra_heap import dijkstra_heap
from core.graph import read_graph
from tests.helpers import assert_valid_result, networkx_distances

DATA = Path(__file__).resolve().parent.parent / "data" / "campus"
CATEGORIES = {"school", "office", "facility", "hostel", "food", "gate", "sports", "landmark"}


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def full():
    return read_graph(DATA / "campus_full.txt")


@pytest.fixture(scope="module")
def places():
    return {p["name"]: p for p in rows("campus_places.csv")}


# ---------- full walkway graph ----------


def test_full_graph_size_and_symmetry(full):
    assert full.n == 3211  # 3,207 from OSM + 4 hand-added path points (P1: 3, P2: 1)
    assert full.m == 7158
    weights = {(e.u, e.v): e.w for e in full.edges}
    assert all(weights[(e.v, e.u)] == e.w for e in full.edges)  # every walkway is two-way
    assert all(e.w >= 0 for e in full.edges)


def test_every_place_reachable_from_every_other(full, places):
    for name in ("SEECS UG Block", "Gate 1 (Main Gate)", "SMME", "Zainab Hostel"):
        dist = dijkstra_heap(full, int(places[name]["vertex"])).dist
        assert all(dist[int(p["vertex"])] < math.inf for p in places.values())


@pytest.mark.parametrize("source", ["SEECS UG Block", "NUST Central Library", "Gate 2", "SCME"])
def test_three_algorithms_agree_and_match_networkx_on_campus(full, places, source):
    s = int(places[source]["vertex"])
    expected = networkx_distances(full, s)
    for algorithm in ALGORITHMS.values():
        r = algorithm(full, s)
        assert r.dist == pytest.approx(expected)
    assert_valid_result(full, dijkstra_heap(full, s))


def test_cli_runs_on_campus_graph(capsys):
    assert cli_main(["--algorithm", "dijkstra-heap", "--input", str(DATA / "campus_full.txt")]) == 0
    out = capsys.readouterr().out
    assert "(3211 vertices, 7158 edges)" in out and "Reachable:  3211 of 3211 vertices" in out


# ---------- places, entrances, hand-added links ----------


def test_places_file(places):
    assert len(places) == 107
    assert {p["category"] for p in places.values()} <= CATEGORIES
    for name, p in places.items():
        assert 0 <= int(p["vertex"]) < 3207  # places attach only to OSM points
        if name in ENTRANCES:
            assert (float(p["entrance_lat"]), float(p["entrance_lon"])) == pytest.approx(ENTRANCES[name])
        else:
            assert p["entrance_lat"] == ""


def test_manual_links_are_in_the_graph(full):
    manual = rows("campus_manual_edges.csv")
    path_ids = [p[0] for p in MANUAL_PATHS for _ in range(len(p[2]) + 1)]  # n points -> n + 1 pieces
    assert [m["id"] for m in manual] == [link[0] for link in MANUAL_LINKS] + path_ids
    edges = {(e.u, e.v): e.w for e in full.edges}
    for m in manual:
        a, b, w = int(m["vertex_a"]), int(m["vertex_b"]), float(m["minutes"])
        assert edges[(a, b)] == w and edges[(b, a)] == w


def test_hand_added_path_p1_shortens_seecs_to_library(full, places):
    nodes = rows("campus_nodes.csv")
    assert [n["osm_node_id"] for n in nodes[3207:]] == ["", "", "", ""]  # hand-added points have no OSM id
    s, t = int(places["SEECS UG Block"]["vertex"]), int(places["NUST Central Library"]["vertex"])
    r = dijkstra_heap(full, s)
    assert r.dist[t] == pytest.approx(3.63, abs=0.01)
    assert {3207, 3208, 3209} <= set(r.path_to(t))


# ---------- small place graph ----------


def test_small_graph(full, places):
    small = read_graph(DATA / "campus_small.txt")
    sp = rows("campus_small_places.csv")
    assert small.n == len(sp) == len(SMALL_GRAPH_PLACES) == 61
    assert [p["name"] for p in sp] == SMALL_GRAPH_PLACES
    assert INF_FREE(dijkstra_heap(small, 0).dist)
    # each edge weight is the real walking time between the two places on the full graph
    for e in small.edges[:40]:
        real = dijkstra_heap(full, int(sp[e.u]["full_vertex"])).dist[int(sp[e.v]["full_vertex"])]
        assert e.w == pytest.approx(real, abs=0.01)
    # going via places can only be longer than (or equal to) the real shortest walk
    s = sp.index(next(p for p in sp if p["name"] == "SEECS UG Block"))
    small_d = dijkstra_heap(small, s).dist
    full_d = dijkstra_heap(full, int(sp[s]["full_vertex"])).dist
    assert all(small_d[i] >= full_d[int(p["full_vertex"])] - 0.05 for i, p in enumerate(sp))


def INF_FREE(dist):  # noqa: N802 (reads as a check)
    return all(d < math.inf for d in dist)


def test_gabriel_rule():
    # a square with a centre point: the centre blocks both diagonals
    pts = [(0.0, 0.0), (0.0, 0.001), (0.001, 0.001), (0.001, 0.0), (0.0005, 0.0005)]
    pairs = set(build.gabriel_edges(pts))
    assert (0, 2) not in pairs and (1, 3) not in pairs
    assert {(0, 4), (1, 4), (2, 4), (3, 4)} <= pairs


# ---------- delivery and negative-cycle variants ----------


def test_delivery_variant(full, places):
    g = read_graph(DATA / "campus_delivery.txt")
    legs = [r for r in rows("campus_delivery_legs.csv") if r["variant"] == "delivery"]
    assert g.n == full.n and g.m == full.m + len(legs) == full.m + 5
    assert all(float(r["cost"]) < 0 for r in legs)
    s = int(places["Ayesha Hostel"]["vertex"])
    r = bellman_ford(g, s)
    assert not r.has_negative_cycle
    assert r.dist == pytest.approx(networkx_distances(g, s))


def test_dijkstra_wrong_on_delivery_variant(places):
    g = read_graph(DATA / "campus_delivery.txt")
    s, t = int(places["Zainab Hostel"]["vertex"]), int(places["Ghazali Hostel 2"]["vertex"])
    correct = bellman_ford(g, s).dist[t]
    for name in ("dijkstra-heap", "dijkstra-array"):
        assert ALGORITHMS[name](g, s).dist[t] > correct + 1  # off by more than a minute


def test_negative_cycle_variant(places):
    g = read_graph(DATA / "campus_negative_cycle.txt")
    r = bellman_ford(g, int(places["Concordia 2 (C2)"]["vertex"]))
    assert r.has_negative_cycle
    cycle = r.negative_cycle
    assert {int(places["Concordia 2 (C2)"]["vertex"]), int(places["SEECS UG Block"]["vertex"])} <= set(cycle)
    cheapest = {}
    for e in g.edges:
        cheapest[(e.u, e.v)] = min(e.w, cheapest.get((e.u, e.v), math.inf))
    closed = cycle + cycle[:1]
    assert sum(cheapest[(a, b)] for a, b in zip(closed, closed[1:], strict=False)) < 0


# ---------- the build is reproducible ----------


def test_rebuild_gives_identical_files(tmp_path, capsys):
    assert build.main(["--output", str(tmp_path)]) == 0
    for name in (
        "campus_full.txt",
        "campus_nodes.csv",
        "campus_places.csv",
        "campus_manual_edges.csv",
        "campus_small.txt",
        "campus_small_places.csv",
        "campus_delivery.txt",
        "campus_negative_cycle.txt",
        "campus_delivery_legs.csv",
    ):
        assert (tmp_path / name).read_bytes().replace(b"\r\n", b"\n") == (DATA / name).read_bytes().replace(
            b"\r\n", b"\n"
        ), name


def test_hand_added_path_p2_stairs_to_sports_complex(full, places):
    """C3 stairs (P2) plus the SEECS shortcut (P1): SEECS UG -> Sports Complex 20.3 -> 7.3 min."""
    s, t = int(places["SEECS UG Block"]["vertex"]), int(places["Sports Complex"]["vertex"])
    r = dijkstra_heap(full, s)
    assert r.dist[t] == pytest.approx(7.30, abs=0.01)
    assert {3207, 3208, 3209, 3210} <= set(r.path_to(t))  # P1's three points and P2's stairs
