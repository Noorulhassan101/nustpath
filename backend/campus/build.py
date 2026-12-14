"""Build the campus graph files from the saved OpenStreetMap snapshot (offline, deterministic).

    python -m campus.build

Outputs in data/campus/:
    campus_full.txt     full walkway graph in the standard format (every path point is a vertex)
    campus_nodes.csv    vertex id, latitude, longitude, OSM node id
    campus_places.csv   cleaned places: id, name, category, latitude, longitude, vertex, snap distance

Rules (see docs/PRD.md section 6):
- walkways = OSM ways tagged highway=footway/path/service/unclassified/track/... with a point inside
  the campus
- only the largest connected part of the network is kept
- every segment becomes two directed edges (walkers ignore car one-way tags)
- weight = segment length in metres / (1.4 m/s * 60), in minutes, rounded to 2 decimals
- each place is attached to its nearest walkway vertex

Map data © OpenStreetMap contributors, Open Database License (ODbL).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from campus.curation import PLACES, SMALL_GRAPH_PLACES
from campus.entrances import ENTRANCES
from campus.manual_paths import MANUAL_LINKS, MANUAL_PATHS
from campus.variants import CYCLE_LEG, DELIVERY_LEGS, REBATE_FACTOR
from core.bellman_ford import bellman_ford
from core.dijkstra_heap import dijkstra_heap
from core.graph import Edge, Graph, write_graph

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "campus"
SNAPSHOT = DATA_DIR / "raw" / "osm_snapshot.json"
CAMPUS_WAY_ID = 407719491
WALKING_SPEED_MPS = 1.4
CREDIT = "Map data (c) OpenStreetMap contributors, Open Database License (ODbL)"


# ---------- geometry ----------


def haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Distance in metres between two (lat, lon) points."""
    r = 6_371_000
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def minutes(metres: float) -> float:
    return round(metres / (WALKING_SPEED_MPS * 60), 2)


def point_in_polygon(lat: float, lon: float, polygon: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(polygon) - 1
    for i in range(len(polygon)):
        yi, xi = polygon[i]
        yj, xj = polygon[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def feature_position(el: dict) -> tuple[float, float] | None:
    if el["type"] == "node":
        return el["lat"], el["lon"]
    geom = el.get("geometry")
    if geom:
        return sum(p["lat"] for p in geom) / len(geom), sum(p["lon"] for p in geom) / len(geom)
    b = el.get("bounds")
    if b:
        return (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
    return None


# ---------- walkway network ----------


@dataclass
class Network:
    graph: Graph
    coords: list[tuple[float, float]]  # vertex id -> (lat, lon)
    osm_ids: list[int | None]  # vertex id -> OSM node id (None for hand-added path points)
    dropped_points: int
    manual_edges: list[tuple[str, int, int, float, str]]  # (link or path id, vertex, vertex, minutes, note)
    osm_vertex_count: int  # vertices 0 .. osm_vertex_count-1 come from OSM; places attach only to these


def build_network(
    elements: list[dict],
    polygon: list[tuple[float, float]],
    manual_links=MANUAL_LINKS,
    manual_paths=MANUAL_PATHS,
) -> Network:
    coord: dict[int, tuple[float, float]] = {}
    segments: list[tuple[int, int]] = []
    for el in elements:
        if el["type"] != "way" or el["id"] == CAMPUS_WAY_ID or "highway" not in el.get("tags", {}):
            continue
        pts = list(zip(el["nodes"], el["geometry"], strict=True))
        if not any(point_in_polygon(g["lat"], g["lon"], polygon) for _, g in pts):
            continue
        for nid, g in pts:
            coord[nid] = (g["lat"], g["lon"])
        segments.extend(zip(el["nodes"], el["nodes"][1:], strict=False))

    for gap, a, b, _, _ in manual_links:
        missing = [n for n in (a, b) if n not in coord]
        if missing:
            raise ValueError(f"manual link {gap}: OSM node(s) {missing} are not on any campus walkway")

    adjacency = defaultdict(set)
    for a, b in segments + [(a, b) for _, a, b, _, _ in manual_links]:
        adjacency[a].add(b)
        adjacency[b].add(a)
    best: set[int] = set()
    seen: set[int] = set()
    for start in sorted(coord):
        if start in seen:
            continue
        component, stack = {start}, [start]
        seen.add(start)
        while stack:
            x = stack.pop()
            for y in adjacency[x]:
                if y not in seen:
                    seen.add(y)
                    component.add(y)
                    stack.append(y)
        if len(component) > len(best):
            best = component

    osm_ids = sorted(best)
    vid = {osm: i for i, osm in enumerate(osm_ids)}
    edges = []
    for a, b in segments:
        if a in best and b in best and a != b:
            w = minutes(haversine_m(coord[a], coord[b]))
            edges.append(Edge(vid[a], vid[b], w))
            edges.append(Edge(vid[b], vid[a], w))
    manual_edges = []
    for gap, a, b, factor, note in manual_links:
        w = minutes(haversine_m(coord[a], coord[b]) * factor)
        edges.append(Edge(vid[a], vid[b], w))
        edges.append(Edge(vid[b], vid[a], w))
        manual_edges.append((gap, vid[a], vid[b], w, note))

    coords = [coord[o] for o in osm_ids]
    ids: list[int | None] = list(osm_ids)
    for path_id, start, points, end, note in manual_paths:
        for n in (start, end):
            if n not in vid:
                raise ValueError(f"manual path {path_id}: OSM node {n} is not on the campus walkway network")
        chain = [vid[start]]
        for lat, lon in points:  # new walkway points, appended after the OSM vertices
            chain.append(len(coords))
            coords.append((lat, lon))
            ids.append(None)
        chain.append(vid[end])
        for a, b in zip(chain, chain[1:], strict=False):
            w = minutes(haversine_m(coords[a], coords[b]))
            edges.append(Edge(a, b, w))
            edges.append(Edge(b, a, w))
            manual_edges.append((path_id, a, b, w, note))

    graph = Graph(len(coords), edges)
    return Network(graph, coords, ids, len(coord) - len(best), manual_edges, len(osm_ids))


# ---------- places ----------


@dataclass
class Place:
    id: int
    name: str
    category: str
    lat: float
    lon: float
    vertex: int
    snap_m: float  # distance from the attachment point (entrance if set, else outline centre) to the vertex
    osm_refs: str
    entrance: tuple[float, float] | None = None


def nearest_vertex(point: tuple[float, float], coords: list[tuple[float, float]]) -> tuple[int, float]:
    best_v, best_d = -1, math.inf
    for v, c in enumerate(coords):
        d = haversine_m(point, c)
        if d < best_d:
            best_v, best_d = v, d
    return best_v, best_d


def build_places(
    elements: list[dict], polygon, network: Network, entrances=ENTRANCES
) -> tuple[list[Place], list[str], list[str]]:
    """Returns (places, raw names not used, curation names not found)."""
    named = []
    for el in elements:
        tags = el.get("tags", {})
        if "name" not in tags or "highway" in tags or el.get("id") == CAMPUS_WAY_ID:
            continue
        pos = feature_position(el)
        if pos and point_in_polygon(*pos, polygon):
            names = {tags["name"].strip().lower()}
            if "name:en" in tags:
                names.add(tags["name:en"].strip().lower())
            named.append((el, pos, names))

    used: set[int] = set()
    missing: list[str] = []
    places: list[Place] = []
    for name, category, raw_names in PLACES:
        wanted = [r.strip().lower() for r in raw_names]
        matches = [(el, pos) for el, pos, names in named if names & set(wanted)]
        if not matches:
            missing.append(name)
            continue

        # position: the first outline (way/relation) in the order raw names are listed, else the first point
        def rank(m, wanted=wanted):
            el, _ = m
            names = {el["tags"]["name"].strip().lower(), el["tags"].get("name:en", "").strip().lower()}
            order = min(wanted.index(n) for n in names if n in wanted)
            return (el["type"] == "node", order)

        el, pos = min(matches, key=rank)
        used.update(id(m[0]) for m in matches)
        entrance = entrances.get(name)
        v, d = nearest_vertex(entrance or pos, network.coords[: network.osm_vertex_count])
        refs = ";".join(f"{m[0]['type'][0]}{m[0]['id']}" for m in matches)
        places.append(
            Place(
                len(places),
                name,
                category,
                round(pos[0], 7),
                round(pos[1], 7),
                v,
                round(d, 1),
                refs,
                entrance,
            )
        )

    unknown = sorted(set(entrances) - {p.name for p in places})
    if unknown:
        raise ValueError(f"entrances given for unknown places: {unknown}")
    unused = sorted({el["tags"]["name"] for el, _, _ in named if id(el) not in used}, key=str.lower)
    return places, unused, missing


# ---------- small place graph ----------


def _local_xy(lat: float, lon: float, lat0: float) -> tuple[float, float]:
    """Metres east/north on a flat local projection (accurate to well under 1% across the campus)."""
    return lon * 111_320 * math.cos(math.radians(lat0)), lat * 110_574


def gabriel_edges(points: list[tuple[float, float]]) -> list[tuple[int, int]]:
    """Pairs (i, j) with no third point inside the circle whose diameter is the segment i-j.

    In words: nothing lies in between the two points.
    """
    lat0 = sum(p[0] for p in points) / len(points)
    xy = [_local_xy(lat, lon, lat0) for lat, lon in points]
    pairs = []
    for i in range(len(xy)):
        for j in range(i + 1, len(xy)):
            cx, cy = (xy[i][0] + xy[j][0]) / 2, (xy[i][1] + xy[j][1]) / 2
            r2 = ((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) / 4
            if all(
                (xy[k][0] - cx) ** 2 + (xy[k][1] - cy) ** 2 >= r2 for k in range(len(xy)) if k != i and k != j
            ):
                pairs.append((i, j))
    return pairs


def build_small_graph(
    network: Network, places: list[Place], names=SMALL_GRAPH_PLACES
) -> tuple[Graph, list[Place]]:
    """Graph of the chosen places; an edge joins places with nothing in between, weighted by the walking time
    between them on the full walkway network."""
    by_name = {p.name: p for p in places}
    missing = [n for n in names if n not in by_name]
    if missing:
        raise ValueError(f"small-graph places not found: {missing}")
    chosen = [by_name[n] for n in names]
    pairs = gabriel_edges([(p.lat, p.lon) for p in chosen])
    dist_from = {}
    edges = []
    for i, j in pairs:
        a = chosen[i].vertex
        if a not in dist_from:
            dist_from[a] = dijkstra_heap(network.graph, a).dist
        w = round(dist_from[a][chosen[j].vertex], 2)
        edges.append(Edge(i, j, w))
        edges.append(Edge(j, i, w))
    return Graph(len(chosen), edges), chosen


# ---------- delivery-cost variants ----------


@dataclass
class Leg:
    pickup: str
    dropoff: str
    u: int  # full-graph vertex of the pickup
    v: int  # full-graph vertex of the drop-off
    walk_min: float
    cost: float


def delivery_legs(network: Network, places: list[Place], pairs: list[tuple[str, str]]) -> list[Leg]:
    by_name = {p.name: p for p in places}
    legs = []
    for pickup, dropoff in pairs:
        missing = [n for n in (pickup, dropoff) if n not in by_name]
        if missing:
            raise ValueError(f"delivery leg uses unknown places: {missing}")
        u, v = by_name[pickup].vertex, by_name[dropoff].vertex
        walk = round(dijkstra_heap(network.graph, u).dist[v], 2)
        legs.append(Leg(pickup, dropoff, u, v, walk, round(walk * (1 - REBATE_FACTOR), 2)))
    return legs


def with_legs(graph: Graph, legs: list[Leg]) -> Graph:
    return Graph(graph.n, graph.edges + [Edge(leg.u, leg.v, leg.cost) for leg in legs])


# ---------- output ----------


def write_outputs(network: Network, places: list[Place], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    comment = (
        "NUST H-12 campus walkway network: every OpenStreetMap path point is a vertex.\n"
        f"Includes {len(network.manual_edges)} hand-added edges where OSM is missing paths "
        "(campus_manual_edges.csv).\n"
        f"Weights are walking minutes at {WALKING_SPEED_MPS} m/s; every path is two-way.\n"
        "Vertex coordinates: campus_nodes.csv. Places: campus_places.csv.\n"
        f"{CREDIT}"
    )
    write_graph(network.graph, out_dir / "campus_full.txt", comment)
    with open(out_dir / "campus_nodes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["vertex", "lat", "lon", "osm_node_id"])
        for v, ((lat, lon), osm) in enumerate(zip(network.coords, network.osm_ids, strict=True)):
            w.writerow([v, lat, lon, osm])
    with open(out_dir / "campus_manual_edges.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "vertex_a", "vertex_b", "minutes", "note"])
        w.writerows(network.manual_edges)
    with open(out_dir / "campus_places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "id",
                "name",
                "category",
                "lat",
                "lon",
                "vertex",
                "snap_m",
                "entrance_lat",
                "entrance_lon",
                "osm_refs",
            ]
        )
        for p in places:
            e_lat, e_lon = (round(p.entrance[0], 7), round(p.entrance[1], 7)) if p.entrance else ("", "")
            w.writerow([p.id, p.name, p.category, p.lat, p.lon, p.vertex, p.snap_m, e_lat, e_lon, p.osm_refs])


def write_small_outputs(small: Graph, chosen: list[Place], out_dir: Path) -> None:
    comment = (
        f"NUST H-12 campus, small graph of {small.n} places for animations and hand-checked routes.\n"
        "Two places are joined when no other place lies inside the circle on the segment between them.\n"
        "Weights are walking minutes between the places along the full walkway network (campus_full.txt).\n"
        f"Vertex i is row i of campus_small_places.csv. {CREDIT}"
    )
    write_graph(small, out_dir / "campus_small.txt", comment)
    with open(out_dir / "campus_small_places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["vertex", "name", "category", "lat", "lon", "place_id", "full_vertex"])
        for v, p in enumerate(chosen):
            w.writerow([v, p.name, p.category, p.lat, p.lon, p.id, p.vertex])


def write_variant_outputs(network: Network, legs: list[Leg], cycle_leg: Leg, out_dir: Path) -> None:
    base = (
        "NUST H-12 campus walkway network plus one-way delivery legs (pickup -> drop-off).\n"
        f"Leg cost = walking time - rebate, rebate = {REBATE_FACTOR} x walking time.\n"
        "Legs: campus_delivery_legs.csv.\n"
    )
    write_graph(
        with_legs(network.graph, legs),
        out_dir / "campus_delivery.txt",
        base + f"No negative cycle (checked with Bellman-Ford). Vertices as in campus_full.txt. {CREDIT}",
    )
    write_graph(
        with_legs(network.graph, legs + [cycle_leg]),
        out_dir / "campus_negative_cycle.txt",
        base
        + f"Plus a paid return leg {cycle_leg.pickup} -> {cycle_leg.dropoff}: a deliberate negative cycle. "
        f"Vertices as in campus_full.txt. {CREDIT}",
    )
    with open(out_dir / "campus_delivery_legs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "pickup", "dropoff", "vertex_from", "vertex_to", "walk_minutes", "cost"])
        for leg in legs:
            w.writerow(["delivery", leg.pickup, leg.dropoff, leg.u, leg.v, leg.walk_min, leg.cost])
        leg = cycle_leg
        w.writerow(["negative_cycle_extra", leg.pickup, leg.dropoff, leg.u, leg.v, leg.walk_min, leg.cost])


def load_snapshot(path: Path = SNAPSHOT) -> tuple[list[dict], list[tuple[float, float]]]:
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    elements = snapshot["elements"]
    boundary = next(e for e in elements if e["type"] == "way" and e["id"] == CAMPUS_WAY_ID)
    polygon = [(p["lat"], p["lon"]) for p in boundary["geometry"]]
    return elements, polygon


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m campus.build", description="Build the campus graph files."
    )
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--output", type=Path, default=DATA_DIR)
    args = parser.parse_args(argv)

    elements, polygon = load_snapshot(args.snapshot)
    network = build_network(elements, polygon)
    places, unused, missing = build_places(elements, polygon, network)
    write_outputs(network, places, args.output)
    small, chosen = build_small_graph(network, places)
    write_small_outputs(small, chosen, args.output)
    legs = delivery_legs(network, places, DELIVERY_LEGS)
    cycle_leg = delivery_legs(network, places, [CYCLE_LEG])[0]
    if bellman_ford(with_legs(network.graph, legs)).has_negative_cycle:
        raise ValueError("the delivery variant contains a negative cycle; lower REBATE_FACTOR")
    if not bellman_ford(with_legs(network.graph, legs + [cycle_leg])).has_negative_cycle:
        raise ValueError("the negative-cycle variant has no negative cycle")
    write_variant_outputs(network, legs, cycle_leg, args.output)

    g = network.graph
    print(f"Delivery variant: {len(legs)} legs, costs {[leg.cost for leg in legs]} (no negative cycle)")
    print(f"Negative-cycle variant: + {cycle_leg.pickup} -> {cycle_leg.dropoff} costing {cycle_leg.cost}")
    print(f"Small graph: {small.n} places, {small.m // 2} two-way edges")
    print(
        f"Full graph: {g.n} vertices, {g.m} directed edges "
        f"({network.dropped_points} disconnected points dropped)"
    )
    print(
        f"Hand-added: {len(network.manual_edges)} edges ({2 * len(network.manual_edges)} directed), "
        f"{g.n - network.osm_vertex_count} new walkway points"
    )
    print(f"Places: {len(places)} kept")
    far = [p for p in places if p.snap_m > 75]
    if far:
        print("Places more than 75 m from the nearest walkway:")
        for p in far:
            print(f"  {p.name}: {p.snap_m} m")
    if missing:
        print("WARNING: curation entries with no matching OSM feature: " + ", ".join(missing))
    print(f"Dropped OSM names ({len(unused)}): " + "; ".join(unused))
    return 0


if __name__ == "__main__":
    sys.exit(main())
