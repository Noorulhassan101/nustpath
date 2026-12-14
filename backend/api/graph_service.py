"""F6: run the algorithms on any graph: uploaded in the standard file format, or generated.

Requests are stateless: the browser sends the graph's text with every request, and Python parses it with the
same reader as the command line. Limits keep every hosted request short.
"""

from __future__ import annotations

import math
import time

from api.campus_service import MAX_BELLMAN_FORD_WORK, ApiError
from benchmarks import generators
from core.algorithms import ALGORITHMS, REQUIRES_NON_NEGATIVE
from core.graph import Graph, GraphFormatError, format_graph, parse_graph
from core.trace import TRACE_MAX_VERTICES, TRACED

MAX_VERTICES = 2_000
MAX_EDGES = 20_000
MAX_TEXT_BYTES = 1_000_000
DRAW_LIMIT = 300  # graphs above this are not drawn (too dense to read)
TABLE_LIMIT = 300  # rows of the distance table sent back
NEGATIVE_WARNING = "This graph has negative costs. Dijkstra's results can't be trusted."


def load(text: str | None) -> Graph:
    if not text or not text.strip():
        raise ApiError("the graph is empty: paste or upload a file in the standard format")
    if len(text.encode("utf-8")) > MAX_TEXT_BYTES:
        raise ApiError(f"the file is larger than {MAX_TEXT_BYTES // 1_000_000} MB")
    try:
        graph = parse_graph(text)
    except GraphFormatError as exc:
        raise ApiError(str(exc)) from None
    if graph.n > MAX_VERTICES or graph.m > MAX_EDGES:
        raise ApiError(
            f"the hosted site accepts up to {MAX_VERTICES:,} vertices and {MAX_EDGES:,} edges "
            f"(this graph has {graph.n:,} and {graph.m:,}); run larger graphs with the command line"
        )
    return graph


def _source(graph: Graph, source) -> int:
    try:
        s = int(source if source not in (None, "") else 0)
    except (TypeError, ValueError):
        s = -1
    if not 0 <= s < graph.n:
        raise ApiError(f"start vertex {source!r} is out of range (0 to {graph.n - 1})")
    return s


def _layout(graph: Graph) -> list[list[float]] | None:
    """Vertex positions in [0, 1] x [0, 1] from a spring layout (vertices joined by edges pull together)."""
    if graph.n > DRAW_LIMIT:
        return None
    import networkx as nx

    h = nx.Graph()
    h.add_nodes_from(range(graph.n))
    h.add_edges_from((e.u, e.v) for e in graph.edges if e.u != e.v)
    pos = nx.spring_layout(h, seed=7, iterations=100)
    xs = [pos[v][0] for v in range(graph.n)]
    ys = [pos[v][1] for v in range(graph.n)]
    span_x = (max(xs) - min(xs)) or 1
    span_y = (max(ys) - min(ys)) or 1
    return [
        [round((xs[v] - min(xs)) / span_x, 4), round((ys[v] - min(ys)) / span_y, 4)] for v in range(graph.n)
    ]


def _num(x: float) -> float | None:
    return None if x == math.inf else round(x, 4)


def describe(graph: Graph, text: str | None = None) -> dict:
    """What the website needs to show a graph before running anything."""
    layout = _layout(graph)
    body = {
        "vertices": graph.n,
        "edges": graph.m,
        "has_negative": graph.has_negative_weight(),
        "drawn": layout is not None,
        "layout": layout,
        "edge_list": [[e.u, e.v, e.w] for e in graph.edges] if layout is not None else None,
        "can_animate": graph.n <= TRACE_MAX_VERTICES,
        "limits": {
            "draw": DRAW_LIMIT,
            "animate": TRACE_MAX_VERTICES,
            "vertices": MAX_VERTICES,
            "edges": MAX_EDGES,
        },
    }
    if text is not None:
        body["text"] = text
    return body


def generate(family: str, vertices, density, seed) -> dict:
    if family not in generators.FAMILIES:
        raise ApiError(f"unknown family {family!r}; choose from {', '.join(generators.FAMILIES)}")
    try:
        n = int(vertices)
        d = float(density) if density not in (None, "") else 0.5
        s = int(seed) if seed not in (None, "") else 1
    except (TypeError, ValueError):
        raise ApiError("vertices and seed must be whole numbers; density a number") from None
    if not 3 <= n <= MAX_VERTICES:
        raise ApiError(f"vertices must be between 3 and {MAX_VERTICES:,}")
    if family == "dense" and not 0 < d <= 1:
        raise ApiError("density must be between 0 and 1")
    if family == "dense" and d * n * (n - 1) > MAX_EDGES * 1.05:
        raise ApiError(
            f"that dense graph would have about {round(d * n * (n - 1)):,} edges (limit {MAX_EDGES:,})"
        )
    graph = generators.generate(family, n, s, d)
    comment = f"{family} graph, {n} vertices, seed {s}" + (f", density {d}" if family == "dense" else "")
    return describe(graph, format_graph(graph, comment))


def run(text: str, algorithm: str, source) -> dict:
    graph = load(text)
    if algorithm not in ALGORITHMS:
        raise ApiError(f"unknown algorithm {algorithm!r}; choose from {', '.join(ALGORITHMS)}")
    if algorithm == "bellman-ford" and graph.n * graph.m > MAX_BELLMAN_FORD_WORK:
        raise ApiError("this graph is too large for Bellman-Ford on the hosted site; run it locally instead")
    s = _source(graph, source)
    start = time.perf_counter()
    result = ALGORITHMS[algorithm](graph, s)
    ms = (time.perf_counter() - start) * 1000
    body = {
        "algorithm": algorithm,
        "source": s,
        "time_ms": round(ms, 3),
        "counts": result.counts,
        "warning": NEGATIVE_WARNING
        if algorithm in REQUIRES_NON_NEGATIVE and graph.has_negative_weight()
        else None,
        "negative_cycle": result.negative_cycle,
    }
    if result.has_negative_cycle:
        return body
    rows = []
    for v in range(min(graph.n, TABLE_LIMIT)):
        try:
            path = result.path_to(v)
        except RuntimeError:  # Dijkstra on negative weights can leave a looping predecessor chain
            path = "loop"
        rows.append({"vertex": v, "distance": _num(result.dist[v]), "path": path})
    reachable = [v for v in range(graph.n) if result.dist[v] != math.inf]
    far = max(reachable, key=lambda v: (result.dist[v], -v))
    body.update(
        {
            "rows": rows,
            "rows_truncated": graph.n > TABLE_LIMIT,
            "reachable": len(reachable),
            "farthest": {"vertex": far, "distance": _num(result.dist[far])},
            "pred": result.pred if graph.n <= DRAW_LIMIT else None,
        }
    )
    return body


def animation(text: str, algorithm: str, source) -> dict:
    graph = load(text)
    if algorithm not in TRACED:
        raise ApiError(f"unknown algorithm {algorithm!r}; choose from {', '.join(TRACED)}")
    if graph.n > TRACE_MAX_VERTICES:
        raise ApiError(f"too large to animate: animations are limited to {TRACE_MAX_VERTICES} vertices")
    s = _source(graph, source)
    result = TRACED[algorithm](graph, s)
    return {
        "algorithm": algorithm,
        "source": s,
        "steps": result.trace,
        "final": [_num(d) for d in result.dist],
        "counts": result.counts,
        "negative_cycle": result.negative_cycle,
    }
