"""Tests for the website's Flask API over the campus graph."""

import json

import pytest

from api import campus_service as svc
from api.index import app
from core.algorithms import ALGORITHMS

client = app.test_client()


def get(url):
    response = client.get(url)
    return response.status_code, response.get_json()


def place_id(name):
    return next(p["id"] for p in svc.campus().places if p["name"] == name)


SEECS = place_id("SEECS UG Block")
LIBRARY = place_id("NUST Central Library")
GATE1 = place_id("Gate 1 (Main Gate)")


def test_campus_data():
    code, data = get("/api/campus")
    assert code == 200
    assert len(data["places"]) == 107
    assert data["default_source"] == SEECS
    assert data["graph"] == {"vertices": 3211, "edges": 7158}
    assert len(data["walkways"]) + len(data["manual_links"]) == 7158 // 2
    assert len(data["manual_links"]) == 21  # 15 links + 4 pieces of P1 + 2 of P2
    assert data["algorithms"] == list(ALGORITHMS)
    assert "OpenStreetMap" in data["credit"]
    json.dumps(data, allow_nan=False)  # valid JSON: no Infinity/NaN


@pytest.mark.parametrize("algorithm", list(ALGORITHMS))
def test_route(algorithm):
    code, r = get(f"/api/route?from={SEECS}&to={GATE1}&algorithm={algorithm}")
    assert code == 200
    assert (r["from"], r["to"], r["algorithm"]) == ("SEECS UG Block", "Gate 1 (Main Gate)", algorithm)
    assert 10 < r["minutes"] < 25
    assert r["metres"] == pytest.approx(r["minutes"] * 84, rel=0.25)  # 1.4 m/s = 84 m per minute
    assert len(r["path"]) > 10
    places = svc.campus().places
    assert r["path"][0] == list(svc.campus().coords[places[SEECS]["vertex"]])
    assert r["path"][-1] == list(svc.campus().coords[places[GATE1]["vertex"]])
    assert r["time_ms"] >= 0 and "relaxations" in r["counts"]


def test_route_same_minutes_for_all_algorithms():
    minutes = {get(f"/api/route?from={LIBRARY}&to={GATE1}&algorithm={a}")[1]["minutes"] for a in ALGORITHMS}
    assert len(minutes) == 1


def test_route_lists_places_passed():
    code, r = get(f"/api/route?from={place_id('SMME')}&to={GATE1}")
    assert code == 200 and r["algorithm"] == "dijkstra-heap"  # default algorithm
    assert isinstance(r["places_passed"], list)
    assert "SMME" not in r["places_passed"] and "Gate 1 (Main Gate)" not in r["places_passed"]


def test_route_to_itself():
    code, r = get(f"/api/route?from={SEECS}&to={SEECS}")
    assert code == 200 and r["minutes"] == 0 and r["metres"] == 0


def test_destinations():
    code, d = get(f"/api/destinations?source={SEECS}")
    assert code == 200
    assert d["source"] == "SEECS UG Block" and len(d["times"]) == 107
    minutes = [t["minutes"] for t in d["times"]]
    assert minutes == sorted(minutes) and minutes[0] == 0
    assert d["times"][-1]["name"] == "NUST Creative Learning School"
    assert len(d["tree"]) > 100


def test_compare():
    code, c = get(f"/api/compare?source={SEECS}&to={LIBRARY}")
    assert code == 200
    assert c["distances_match"] is True
    assert [r["algorithm"] for r in c["results"]] == list(ALGORITHMS)
    assert len({r["minutes_to_target"] for r in c["results"]}) == 1
    assert c["note"] == "single run, not a benchmark"
    assert "scans" in c["results"][1]["counts"] and "heap_pushes" in c["results"][0]["counts"]


def test_compare_without_target():
    code, c = get(f"/api/compare?source={SEECS}")
    assert code == 200 and c["target"] is None and "minutes_to_target" not in c["results"][0]


@pytest.mark.parametrize(
    "url, fragment",
    [
        ("/api/route?from=9999&to=1", "unknown place"),
        ("/api/route?from=abc&to=1", "unknown place"),
        ("/api/route?to=1", "unknown place"),
        (f"/api/route?from={SEECS}&to=1&algorithm=bfs", "unknown algorithm"),
        ("/api/destinations?source=-5", "unknown place"),
        ("/api/compare", "unknown place"),
    ],
)
def test_bad_requests(url, fragment):
    code, body = get(url)
    assert code == 400 and fragment in body["error"]


def test_unknown_endpoint():
    code, body = get("/api/nope")
    assert code == 404 and "no such endpoint" in body["error"]


def test_bellman_ford_cap(monkeypatch):
    monkeypatch.setattr(svc, "MAX_BELLMAN_FORD_WORK", 1000)
    code, body = get(f"/api/route?from={SEECS}&to={GATE1}&algorithm=bellman-ford")
    assert code == 400 and "too large for Bellman-Ford" in body["error"]
    assert get(f"/api/route?from={SEECS}&to={GATE1}&algorithm=dijkstra-heap")[0] == 200


# ---------- F4: negative weights ----------


def test_negative_data():
    code, d = get("/api/negative")
    assert code == 200
    assert len(d["delivery_legs"]) == 5 and all(leg["cost"] < 0 for leg in d["delivery_legs"])
    assert d["cycle_leg"]["pickup"] == "SEECS UG Block" and d["cycle_leg"]["dropoff"] == "Concordia 2 (C2)"
    assert d["default_from"] == place_id("Zainab Hostel") and d["default_to"] == place_id("Ghazali Hostel 2")
    assert "can't be trusted" in d["warning"]


def test_negative_route_shows_dijkstra_wrong():
    code, r = get(f"/api/negative/route?from={place_id('Zainab Hostel')}&to={place_id('Ghazali Hostel 2')}")
    assert code == 200
    assert r["dijkstra_wrong"] is True
    assert r["dijkstra"]["minutes"] == pytest.approx(17.69, abs=0.01)
    assert r["bellman_ford"]["minutes"] == pytest.approx(15.89, abs=0.01)
    assert r["difference_minutes"] == pytest.approx(1.80, abs=0.01)
    assert r["bellman_ford"]["path"] and len(r["bellman_ford"]["path"]) > 5


def test_negative_route_where_dijkstra_happens_to_be_right():
    code, r = get(f"/api/negative/route?from={SEECS}&to={GATE1}")
    assert code == 200 and r["dijkstra_wrong"] is False and r["difference_minutes"] == 0


def test_negative_cycle_detected_and_located():
    code, c = get(f"/api/negative/cycle?source={place_id('Concordia 2 (C2)')}")
    assert code == 200
    assert c["has_negative_cycle"] is True
    assert c["cycle"][0] == c["cycle"][-1]  # closed loop for drawing
    assert c["cycle_cost"] == pytest.approx(-2.52, abs=0.01)
    assert c["cycle_places"] == ["Concordia 2 (C2)", "SEECS UG Block"]  # one name per walkway point


@pytest.mark.parametrize("url", ["/api/negative/route?from=1", "/api/negative/cycle?source=x"])
def test_negative_bad_requests(url):
    code, body = get(url)
    assert code == 400 and "unknown place" in body["error"]


# ---------- F5: animation ----------


def replay(n, source, steps):
    dist = [None] * n
    dist[source] = 0
    for step in steps:
        for v, d, _ in step["changes"]:
            dist[v] = d
    return dist


@pytest.mark.parametrize("algorithm", list(ALGORITHMS))
def test_animation(algorithm):
    code, a = get(f"/api/animation?algorithm={algorithm}")
    assert code == 200
    assert len(a["places"]) == 61 and len(a["edges"]) == 110
    assert a["places"][a["source"]]["name"] == "SEECS UG Block"  # default start
    assert len(a["steps"]) >= 1
    # replaying the changes rebuilds the final distances (what the website's player does)
    final = replay(61, a["source"], a["steps"])
    assert [round(d, 2) if d is not None else None for d in final] == a["final"]
    json.dumps(a, allow_nan=False)


def test_animation_dijkstra_one_step_per_place():
    code, a = get("/api/animation?algorithm=dijkstra-array&source=0")
    assert code == 200 and a["source"] == 0
    assert len(a["steps"]) == 61 and a["steps"][0]["settled"] == 0


def test_animation_bellman_ford_rounds():
    code, a = get("/api/animation?algorithm=bellman-ford")
    assert code == 200 and all("round" in s for s in a["steps"])


@pytest.mark.parametrize(
    "url, fragment",
    [
        ("/api/animation?algorithm=bfs", "unknown algorithm"),
        ("/api/animation?source=61", "unknown small-graph vertex"),
    ],
)
def test_animation_bad_requests(url, fragment):
    code, body = get(url)
    assert code == 400 and fragment in body["error"]


# ---------- F7: benchmark results ----------


def test_benchmarks():
    code, b = get("/api/benchmarks")
    assert code == 200
    assert b["environment"]["repetitions"] == 10 and b["environment"]["python"].startswith("3.13")
    families = {r["family"] for r in b["results"]}
    assert families == {"sparse", "dense", "density_sweep", "negative_edges", "negative_cycle", "adverse"}
    assert len(b["results"]) == 108


def test_benchmarks_missing_file(monkeypatch, tmp_path):
    monkeypatch.setattr(svc, "RESULTS_JSON", tmp_path / "nope.json")
    svc.benchmark_results.cache_clear()
    try:
        code, body = get("/api/benchmarks")
        assert code == 400 and "no benchmark results" in body["error"]
    finally:
        svc.benchmark_results.cache_clear()
