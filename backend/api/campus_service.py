"""Campus data and queries behind the website's API. Loaded once per server process."""

from __future__ import annotations

import csv
import math
import time
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from core.algorithms import ALGORITHMS
from core.graph import Graph, read_graph
from core.result import SSSPResult

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "campus"
DEFAULT_SOURCE = "SEECS UG Block"
# Bellman-Ford does at most V x E relaxations. Refuse graphs beyond this on the hosted site, so a request
# cannot run for minutes. The campus graph is 3,207 x 7,146 = 22.9 million (about 60 ms in practice).
MAX_BELLMAN_FORD_WORK = 50_000_000


class ApiError(ValueError):
    """A request the API refuses, with a message for the user (HTTP 400)."""


def _haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    r = 6_371_000
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


@dataclass(frozen=True)
class Campus:
    graph: Graph
    coords: list[tuple[float, float]]
    places: list[dict]
    place_at_vertex: dict[int, list[int]]  # vertex -> ids of places attached there
    manual: set[tuple[int, int]]  # hand-added links (undirected)


@cache
def campus() -> Campus:
    graph = read_graph(DATA_DIR / "campus_full.txt")
    with open(DATA_DIR / "campus_nodes.csv", encoding="utf-8") as f:
        coords = [(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)]
    with open(DATA_DIR / "campus_places.csv", encoding="utf-8") as f:
        places = [
            {
                "id": int(r["id"]),
                "name": r["name"],
                "category": r["category"],
                "lat": float(r["lat"]),
                "lon": float(r["lon"]),
                "vertex": int(r["vertex"]),
            }
            for r in csv.DictReader(f)
        ]
    with open(DATA_DIR / "campus_manual_edges.csv", encoding="utf-8") as f:
        manual = {tuple(sorted((int(r["vertex_a"]), int(r["vertex_b"])))) for r in csv.DictReader(f)}
    at_vertex: dict[int, list[int]] = {}
    for p in places:
        at_vertex.setdefault(p["vertex"], []).append(p["id"])
    return Campus(graph, coords, places, at_vertex, manual)


# ---------- helpers ----------


def place(place_id) -> dict:
    c = campus()
    try:
        i = int(place_id)
    except (TypeError, ValueError):
        i = -1
    if not 0 <= i < len(c.places):  # also rejects negative ids, which Python indexing would accept
        raise ApiError(f"unknown place id {place_id!r}")
    return c.places[i]


def check_algorithm(name: str) -> None:
    if name not in ALGORITHMS:
        raise ApiError(f"unknown algorithm {name!r}; choose from {', '.join(ALGORITHMS)}")
    g = campus().graph
    if name == "bellman-ford" and g.n * g.m > MAX_BELLMAN_FORD_WORK:
        raise ApiError("this graph is too large for Bellman-Ford on the hosted site; run it locally instead")


def run(name: str, source_vertex: int) -> tuple[SSSPResult, float]:
    check_algorithm(name)
    start = time.perf_counter()
    result = ALGORITHMS[name](campus().graph, source_vertex)
    return result, (time.perf_counter() - start) * 1000


def minutes(x: float) -> float | None:
    return None if x == math.inf else round(x, 2)


def path_metres(path: list[int]) -> float:
    coords = campus().coords
    return sum(_haversine_m(coords[a], coords[b]) for a, b in zip(path, path[1:], strict=False))


# ---------- queries ----------


def campus_data() -> dict:
    """Everything the map needs: places and walkway segments (each drawn once)."""
    c = campus()
    seen, walkways, manual = set(), [], []
    for e in c.graph.edges:
        key = (min(e.u, e.v), max(e.u, e.v))
        if key in seen:
            continue
        seen.add(key)
        segment = [list(c.coords[e.u]), list(c.coords[e.v])]
        (manual if key in c.manual else walkways).append(segment)
    return {
        "places": [{k: p[k] for k in ("id", "name", "category", "lat", "lon")} for p in c.places],
        "walkways": walkways,
        "manual_links": manual,
        "default_source": next(p["id"] for p in c.places if p["name"] == DEFAULT_SOURCE),
        "graph": {"vertices": c.graph.n, "edges": c.graph.m},
        "algorithms": list(ALGORITHMS),
        "credit": "Map data © OpenStreetMap contributors (ODbL)",
    }


def route(from_id, to_id, algorithm: str) -> dict:
    c = campus()
    a, b = place(from_id), place(to_id)
    result, ms = run(algorithm, a["vertex"])
    path = result.path_to(b["vertex"])
    if path is None:
        raise ApiError(f"no walking route from {a['name']} to {b['name']}")
    passed = []
    for v in path[1:-1]:
        for pid in c.place_at_vertex.get(v, []):
            if pid not in (a["id"], b["id"]) and c.places[pid]["name"] not in passed:
                passed.append(c.places[pid]["name"])
    return {
        "from": a["name"],
        "to": b["name"],
        "algorithm": algorithm,
        "minutes": minutes(result.dist[b["vertex"]]),
        "metres": round(path_metres(path)),
        "path": [list(c.coords[v]) for v in path],
        "places_passed": passed,
        "time_ms": round(ms, 3),
        "counts": result.counts,
    }


def all_destinations(source_id, algorithm: str) -> dict:
    """Walking time to every place, and the shortest-path tree that reaches them."""
    c = campus()
    s = place(source_id)
    result, ms = run(algorithm, s["vertex"])
    tree: set[tuple[int, int]] = set()
    for p in c.places:
        path = result.path_to(p["vertex"]) or []
        tree.update(zip(path, path[1:], strict=False))
    times = sorted(
        ({"id": p["id"], "name": p["name"], "minutes": minutes(result.dist[p["vertex"]])} for p in c.places),
        key=lambda t: (t["minutes"] is None, t["minutes"] if t["minutes"] is not None else 0),
    )
    return {
        "source": s["name"],
        "algorithm": algorithm,
        "times": times,
        "tree": [[list(c.coords[u]), list(c.coords[v])] for u, v in sorted(tree)],
        "time_ms": round(ms, 3),
        "counts": result.counts,
    }


def compare(source_id, to_id=None) -> dict:
    """Run all three algorithms from the same place on the same graph."""
    c = campus()
    s = place(source_id)
    target = place(to_id) if to_id not in (None, "") else None
    rows, dists = [], []
    for name in ALGORITHMS:
        result, ms = run(name, s["vertex"])
        dists.append(result.dist)
        row = {"algorithm": name, "time_ms": round(ms, 3), "counts": result.counts}
        if target is not None:
            row["minutes_to_target"] = minutes(result.dist[target["vertex"]])
        rows.append(row)
    return {
        "source": s["name"],
        "target": target["name"] if target else None,
        "graph": {"vertices": c.graph.n, "edges": c.graph.m},
        "distances_match": all(d == dists[0] for d in dists[1:]),
        "results": rows,
        "note": "single run, not a benchmark",
    }
