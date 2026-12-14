"""Tests for F6: running the algorithms on uploaded or generated graphs through the API."""

import json
from pathlib import Path

import pytest

from api import graph_service
from api.index import app

client = app.test_client()
SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def post(url, body):
    r = client.post(url, json=body)
    return r.status_code, r.get_json()


def text(name):
    return (SAMPLES / name).read_text()


def test_load_small_graph_is_drawn():
    code, d = post("/api/graph/load", {"text": text("small.txt")})
    assert code == 200
    assert (d["vertices"], d["edges"], d["has_negative"]) == (5, 7, False)
    assert d["drawn"] and len(d["layout"]) == 5 and all(0 <= x <= 1 and 0 <= y <= 1 for x, y in d["layout"])
    assert len(d["edge_list"]) == 7 and d["can_animate"]


@pytest.mark.parametrize("algorithm", ["dijkstra-heap", "dijkstra-array", "bellman-ford"])
def test_run_small(algorithm):
    code, r = post("/api/graph/run", {"text": text("small.txt"), "algorithm": algorithm, "source": 0})
    assert code == 200
    assert [row["distance"] for row in r["rows"]] == [0, 3, 1, 4, 6]
    assert r["rows"][4]["path"] == [0, 2, 1, 3, 4]
    assert r["farthest"] == {"vertex": 4, "distance": 6}
    assert r["warning"] is None and r["negative_cycle"] is None
    assert r["pred"] == [None, 2, 0, 1, 3]


def test_run_negative_weights_warns_dijkstra_only():
    body = {"text": text("dijkstra_fails.txt"), "source": 0}
    _, dj = post("/api/graph/run", {**body, "algorithm": "dijkstra-heap"})
    _, bf = post("/api/graph/run", {**body, "algorithm": "bellman-ford"})
    assert "can't be trusted" in dj["warning"] and bf["warning"] is None
    assert dj["rows"][3]["distance"] == 3 and bf["rows"][3]["distance"] == -3


def test_run_negative_cycle_reported():
    code, r = post("/api/graph/run", {"text": text("negative_cycle.txt"), "algorithm": "bellman-ford"})
    assert code == 200 and sorted(r["negative_cycle"]) == [1, 2, 3] and "rows" not in r


def test_run_dijkstra_on_negative_cycle_does_not_crash():
    code, r = post("/api/graph/run", {"text": text("negative_cycle.txt"), "algorithm": "dijkstra-heap"})
    assert code == 200 and any(row["path"] == "loop" for row in r["rows"])


def test_unreachable_vertices():
    _, r = post("/api/graph/run", {"text": "4 2\n0 1 5\n2 3 1\n", "algorithm": "dijkstra-heap", "source": 0})
    assert [row["distance"] for row in r["rows"]] == [0, 5, None, None]
    assert r["rows"][2]["path"] is None and r["reachable"] == 2


@pytest.mark.parametrize("family", ["sparse", "dense", "negative_edges", "negative_cycle", "adverse"])
def test_generate(family):
    r = client.get(f"/api/graph/generate?family={family}&vertices=40&density=0.2&seed=3")
    d = r.get_json()
    assert r.status_code == 200 and d["vertices"] == 40 and d["drawn"]
    assert d["text"].startswith(f"# {family} graph, 40 vertices, seed 3")
    again = client.get(f"/api/graph/generate?family={family}&vertices=40&density=0.2&seed=3").get_json()
    assert again["text"] == d["text"]  # same seed, same graph
    code, loaded = post("/api/graph/load", {"text": d["text"]})
    assert code == 200 and loaded["edges"] == d["edges"]


def test_large_graph_not_drawn_or_animated():
    d = client.get("/api/graph/generate?family=sparse&vertices=500&seed=1").get_json()
    assert d["drawn"] is False and d["layout"] is None and d["can_animate"] is False
    code, r = post("/api/graph/run", {"text": d["text"], "algorithm": "dijkstra-heap"})
    assert (
        code == 200
        and len(r["rows"]) == graph_service.TABLE_LIMIT
        and r["rows_truncated"]
        and r["pred"] is None
    )
    code, err = post("/api/graph/animation", {"text": d["text"], "algorithm": "dijkstra-heap"})
    assert code == 400 and "too large to animate" in err["error"]


@pytest.mark.parametrize("algorithm", ["dijkstra-heap", "dijkstra-array", "bellman-ford"])
def test_animation(algorithm):
    code, a = post("/api/graph/animation", {"text": text("small.txt"), "algorithm": algorithm, "source": 0})
    assert code == 200 and a["source"] == 0 and a["final"] == [0, 3, 1, 4, 6] and len(a["steps"]) >= 1
    json.dumps(a, allow_nan=False)


@pytest.mark.parametrize(
    "url, body, fragment",
    [
        ("/api/graph/load", {"text": ""}, "empty"),
        ("/api/graph/load", {"text": "3 1\n0 5 1\n"}, "line 2"),
        ("/api/graph/load", {}, "empty"),
        ("/api/graph/run", {"text": "2 1\n0 1 1\n", "algorithm": "bfs"}, "unknown algorithm"),
        ("/api/graph/run", {"text": "2 1\n0 1 1\n", "source": 5}, "out of range"),
        ("/api/graph/run", {"text": "2001 0\n"}, "up to 2,000 vertices"),
    ],
)
def test_bad_input(url, body, fragment):
    code, err = post(url, body)
    assert code == 400 and fragment in err["error"]


def test_body_must_be_json():
    r = client.post("/api/graph/run", data="not json", content_type="text/plain")
    assert r.status_code == 400 and "JSON" in r.get_json()["error"]


@pytest.mark.parametrize(
    "query, fragment",
    [
        ("family=tree&vertices=10", "unknown family"),
        ("family=sparse&vertices=2", "between 3 and"),
        ("family=sparse&vertices=x", "whole numbers"),
        ("family=dense&vertices=2000&density=0.5", "limit 20,000"),
    ],
)
def test_generate_bad_input(query, fragment):
    r = client.get(f"/api/graph/generate?{query}")
    assert r.status_code == 400 and fragment in r.get_json()["error"]
