"""Campus case-study analysis (proposal section 5): farthest places from SEECS and the busiest walkways.

    python -m campus.analysis

Uses the full walkway graph (data/campus/campus_full.txt) and writes:
    data/campus/analysis/farthest_from_seecs.csv   every place by walking time from SEECS UG Block
    data/campus/analysis/busiest_walkways.csv      walkway areas used by the most place-to-place routes
    ../docs/figures/campus_routes.png              map: walkway use and walking time from SEECS
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

from campus.build import DATA_DIR, haversine_m  # noqa: E402
from core.dijkstra_heap import dijkstra_heap  # noqa: E402
from core.graph import read_graph  # noqa: E402

SOURCE = "SEECS UG Block"
OUT_DIR = DATA_DIR / "analysis"
FIGURE = Path(__file__).resolve().parents[2] / "docs" / "figures" / "campus_routes.png"
CLUSTER_M = 60  # busiest segments closer than this are reported as one walkway area


def load(data_dir: Path = DATA_DIR):
    graph = read_graph(data_dir / "campus_full.txt")
    with open(data_dir / "campus_nodes.csv", encoding="utf-8") as f:
        coords = [(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)]
    with open(data_dir / "campus_places.csv", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    return graph, coords, places


def farthest_from(graph, coords, places, source_name: str = SOURCE) -> list[dict]:
    src = next(p for p in places if p["name"] == source_name)
    result = dijkstra_heap(graph, int(src["vertex"]))
    rows = []
    for p in places:
        v = int(p["vertex"])
        path = result.path_to(v)
        metres = sum(haversine_m(coords[a], coords[b]) for a, b in zip(path, path[1:], strict=False))
        rows.append(
            {
                "place": p["name"],
                "category": p["category"],
                "walk_minutes": round(result.dist[v], 2),
                "route_metres": round(metres),
                "straight_metres": round(
                    haversine_m((float(src["lat"]), float(src["lon"])), (float(p["lat"]), float(p["lon"])))
                ),
            }
        )
    rows.sort(key=lambda r: -r["walk_minutes"])
    return rows


def segment_usage(graph, places) -> Counter:
    """How many shortest routes between pairs of places use each walkway segment (undirected)."""
    usage: Counter = Counter()
    vertices = [int(p["vertex"]) for p in places]
    for i, s in enumerate(vertices):
        result = dijkstra_heap(graph, s)
        for j, t in enumerate(vertices):
            if i == j or s == t:
                continue
            path = result.path_to(t)
            for a, b in zip(path, path[1:], strict=False):
                usage[(min(a, b), max(a, b))] += 1
    return usage


def busiest_areas(usage: Counter, coords, places, top: int = 10) -> list[dict]:
    """Top walkway areas: the busiest segments, one per CLUSTER_M-metre area, with the nearest places."""
    picked: list[dict] = []
    for (a, b), count in usage.most_common():
        mid = ((coords[a][0] + coords[b][0]) / 2, (coords[a][1] + coords[b][1]) / 2)
        if any(haversine_m(mid, (r["lat"], r["lon"])) < CLUSTER_M for r in picked):
            continue
        near = sorted(places, key=lambda p: haversine_m(mid, (float(p["lat"]), float(p["lon"]))))[:2]
        picked.append(
            {
                "routes": count,
                "lat": round(mid[0], 6),
                "lon": round(mid[1], 6),
                "between": " / ".join(p["name"] for p in near),
            }
        )
        if len(picked) == top:
            break
    return picked


def draw(graph, coords, places, usage: Counter, farthest: list[dict], path: Path) -> None:
    times = {r["place"]: r["walk_minutes"] for r in farthest}
    seen = set()
    segs, widths, colors = [], [], []
    peak = max(usage.values())
    for e in graph.edges:
        key = (min(e.u, e.v), max(e.u, e.v))
        if key in seen:
            continue
        seen.add(key)
        share = usage.get(key, 0) / peak
        segs.append([(coords[e.u][1], coords[e.u][0]), (coords[e.v][1], coords[e.v][0])])
        widths.append(0.6 + 5 * share)
        colors.append((0.15, 0.25, 0.55, 0.25 + 0.75 * share))
    fig, ax = plt.subplots(figsize=(14, 12))
    ax.add_collection(LineCollection(segs, linewidths=widths, colors=colors, zorder=1))
    xs = [float(p["lon"]) for p in places]
    ys = [float(p["lat"]) for p in places]
    sc = ax.scatter(
        xs,
        ys,
        c=[times[p["name"]] for p in places],
        cmap="RdYlGn_r",
        s=45,
        edgecolors="black",
        lw=0.4,
        zorder=3,
    )
    src = next(p for p in places if p["name"] == SOURCE)
    ax.scatter(
        [float(src["lon"])],
        [float(src["lat"])],
        marker="*",
        s=400,
        color="gold",
        edgecolors="black",
        zorder=4,
    )
    ax.annotate(
        "SEECS",
        (float(src["lon"]), float(src["lat"])),
        xytext=(8, 8),
        textcoords="offset points",
        weight="bold",
    )
    east_edge = max(xs) - 0.25 * (max(xs) - min(xs))
    for r in farthest[:5]:
        p = next(p for p in places if p["name"] == r["place"])
        left = float(p["lon"]) > east_edge  # label on the left near the east edge, so it stays inside the map
        ax.annotate(f"{r['place']} ({r['walk_minutes']:.0f} min)", (float(p["lon"]), float(p["lat"])),
                    xytext=(-8 if left else 6, -12), textcoords="offset points", fontsize=8,
                    ha="right" if left else "left")  # fmt: skip
    fig.colorbar(sc, ax=ax, shrink=0.6, label="walking minutes from SEECS UG Block")
    ax.set_aspect(1 / 0.8326)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(
        "NUST H-12: walking time from SEECS (dots) and walkway use by shortest routes"
        " between all places (lines)"
    )
    ax.text(0.01, 0.01, "Map data © OpenStreetMap contributors (ODbL)", transform=ax.transAxes, fontsize=8)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m campus.analysis", description="Campus case-study analysis."
    )
    parser.add_argument("--figure", type=Path, default=FIGURE)
    args = parser.parse_args(argv)
    graph, coords, places = load()
    farthest = farthest_from(graph, coords, places)
    usage = segment_usage(graph, places)
    busiest = busiest_areas(usage, coords, places)
    write_csv(farthest, OUT_DIR / "farthest_from_seecs.csv")
    write_csv(busiest, OUT_DIR / "busiest_walkways.csv")
    draw(graph, coords, places, usage, farthest, args.figure)
    pairs = len(places) * (len(places) - 1)
    print(f"Routes analysed: {pairs} (every ordered pair of {len(places)} places)")
    print("Farthest from SEECS UG Block:")
    for r in farthest[:10]:
        print(
            f"  {r['place']:40s} {r['walk_minutes']:6.2f} min  "
            f"({r['route_metres']} m walked, {r['straight_metres']} m straight)"
        )
    print("Busiest walkway areas:")
    for r in busiest:
        print(f"  {r['routes']:5d} routes  near {r['between']}  ({r['lat']}, {r['lon']})")
    print(f"Figure: {args.figure}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
