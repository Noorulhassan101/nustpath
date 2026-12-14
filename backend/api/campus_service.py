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
# cannot run for minutes. The campus graph is 3,210 x 7,154 = 23.0 million (about 60 ms in practice).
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


# ---------- F4: negative weights ----------

NEGATIVE_WARNING = "This map has negative costs. Dijkstra's results can't be trusted."
DEMO_FROM, DEMO_TO = "Zainab Hostel", "Ghazali Hostel 2"  # Dijkstra's largest error on the delivery map
CYCLE_SOURCE = "Concordia 2 (C2)"


@cache
def negative_maps() -> dict:
    """The delivery map, the negative-cycle map, and their paid delivery legs."""
    with open(DATA_DIR / "campus_delivery_legs.csv", encoding="utf-8") as f:
        legs = list(csv.DictReader(f))
    return {
        "delivery": read_graph(DATA_DIR / "campus_delivery.txt"),
        "negative_cycle": read_graph(DATA_DIR / "campus_negative_cycle.txt"),
        "legs": legs,
    }


def _place_id(name: str) -> int:
    return next(p["id"] for p in campus().places if p["name"] == name)


def _leg_json(leg: dict) -> dict:
    coords = campus().coords
    return {
        "pickup": leg["pickup"],
        "dropoff": leg["dropoff"],
        "from": list(coords[int(leg["vertex_from"])]),
        "to": list(coords[int(leg["vertex_to"])]),
        "walk_minutes": float(leg["walk_minutes"]),
        "cost": float(leg["cost"]),
    }


def negative_data() -> dict:
    legs = negative_maps()["legs"]
    return {
        "warning": NEGATIVE_WARNING,
        "delivery_legs": [_leg_json(leg) for leg in legs if leg["variant"] == "delivery"],
        "cycle_leg": next(_leg_json(leg) for leg in legs if leg["variant"] == "negative_cycle_extra"),
        "default_from": _place_id(DEMO_FROM),
        "default_to": _place_id(DEMO_TO),
        "cycle_source": _place_id(CYCLE_SOURCE),
    }


def _route_on(graph: Graph, name: str, source_vertex: int, target_vertex: int) -> dict:
    coords = campus().coords
    start = time.perf_counter()
    result = ALGORITHMS[name](graph, source_vertex)
    ms = (time.perf_counter() - start) * 1000
    try:
        path = result.path_to(target_vertex)
        route = [list(coords[v]) for v in path] if path else None
    except RuntimeError:  # Dijkstra on negative weights can leave a looping predecessor chain
        route = None
    return {
        "algorithm": name,
        "minutes": minutes(result.dist[target_vertex]),
        "path": route,
        "time_ms": round(ms, 3),
        "counts": result.counts,
    }


def negative_route(from_id, to_id) -> dict:
    """Dijkstra (heap) and Bellman-Ford on the delivery map, side by side."""
    a, b = place(from_id), place(to_id)
    graph = negative_maps()["delivery"]
    dijkstra = _route_on(graph, "dijkstra-heap", a["vertex"], b["vertex"])
    bellman = _route_on(graph, "bellman-ford", a["vertex"], b["vertex"])
    wrong = dijkstra["minutes"] != bellman["minutes"]
    return {
        "from": a["name"],
        "to": b["name"],
        "warning": NEGATIVE_WARNING,
        "dijkstra": dijkstra,
        "bellman_ford": bellman,
        "dijkstra_wrong": wrong,
        "difference_minutes": round(dijkstra["minutes"] - bellman["minutes"], 2) if wrong else 0.0,
    }


def negative_cycle(source_id) -> dict:
    """Bellman-Ford on the negative-cycle map: reports and locates the loop."""
    c = campus()
    s = place(source_id)
    graph = negative_maps()["negative_cycle"]
    start = time.perf_counter()
    result = ALGORITHMS["bellman-ford"](graph, s["vertex"])
    ms = (time.perf_counter() - start) * 1000
    body = {"source": s["name"], "has_negative_cycle": result.has_negative_cycle, "time_ms": round(ms, 3)}
    if not result.has_negative_cycle:
        return body
    cycle = result.negative_cycle
    cheapest: dict[tuple[int, int], float] = {}
    for e in graph.edges:
        cheapest[(e.u, e.v)] = min(e.w, cheapest.get((e.u, e.v), math.inf))
    closed = cycle + cycle[:1]
    # One name per walkway point on the loop (SEECS UG and PG attach to the same point: name it once).
    places_on = [c.places[c.place_at_vertex[v][0]]["name"] for v in cycle if c.place_at_vertex.get(v)]
    body.update(
        {
            "cycle": [list(c.coords[v]) for v in closed],
            "cycle_cost": round(sum(cheapest[(u, v)] for u, v in zip(closed, closed[1:], strict=False)), 2),
            "cycle_places": places_on,
            "counts": result.counts,
        }
    )
    return body


# ---------- F5: step-by-step animation on the small place graph ----------


@cache
def small_graph() -> tuple[Graph, list[dict]]:
    graph = read_graph(DATA_DIR / "campus_small.txt")
    with open(DATA_DIR / "campus_small_places.csv", encoding="utf-8") as f:
        places = [
            {"vertex": int(r["vertex"]), "place_id": int(r["place_id"]), "name": r["name"],
             "lat": float(r["lat"]), "lon": float(r["lon"])}
            for r in csv.DictReader(f)
        ]  # fmt: skip
    return graph, places


def animation(algorithm: str, source) -> dict:
    """The small graph plus a step-by-step trace of the algorithm.

    The website replays the trace; it never recomputes anything.
    """
    from core.trace import TRACED

    if algorithm not in TRACED:
        raise ApiError(f"unknown algorithm {algorithm!r}; choose from {', '.join(TRACED)}")
    graph, places = small_graph()
    if source in (None, ""):
        s = next(p["vertex"] for p in places if p["name"] == DEFAULT_SOURCE)
    else:
        try:
            s = int(source)
        except ValueError:
            s = -1
        if not 0 <= s < graph.n:
            raise ApiError(f"unknown small-graph vertex {source!r} (0 to {graph.n - 1})")
    result = TRACED[algorithm](graph, s)
    edges = sorted({(min(e.u, e.v), max(e.u, e.v), e.w) for e in graph.edges})
    return {
        "algorithm": algorithm,
        "source": s,
        "places": places,
        "edges": [list(e) for e in edges],
        "steps": result.trace,
        "final": [minutes(d) for d in result.dist],
        "counts": result.counts,
        "negative_cycle": result.negative_cycle,
    }


# ---------- F7: benchmark results ----------

RESULTS_JSON = Path(__file__).resolve().parent.parent / "benchmarks" / "results" / "results.json"


@cache
def benchmark_results() -> dict:
    """The saved results of the laptop benchmark run (the website never runs benchmarks)."""
    import json

    if not RESULTS_JSON.exists():
        raise ApiError("no benchmark results saved yet; run `python -m benchmarks.run` on a laptop")
    return json.loads(RESULTS_JSON.read_text(encoding="utf-8"))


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
