"""Graph data structure and the graph file reader.

File format
-----------
    # comment lines start with '#'; blank lines are ignored
    n m          first line: number of vertices, number of edges
    u v w        then exactly m lines, one directed edge each

- Vertices are numbered 0 .. n-1 (n >= 1).
- Edges are directed; a two-way path is written as two lines.
- Weights are whole or decimal numbers and may be negative; inf and nan are rejected.
- Self-loops and parallel edges are allowed.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

Weight = int | float


class GraphFormatError(ValueError):
    """Raised when a graph file is malformed. Carries the 1-based line number when known."""

    def __init__(self, message: str, line: int | None = None):
        self.line = line
        super().__init__(f"line {line}: {message}" if line is not None else message)


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    w: Weight


@dataclass
class Graph:
    """A directed weighted graph, kept both as an edge list and as an adjacency list.

    - ``edges``: every edge in file order (used by Bellman-Ford).
    - ``adj[u]``: list of ``(v, w)`` pairs for edges leaving ``u`` (used by both Dijkstra versions).
    """

    n: int
    edges: list[Edge] = field(default_factory=list)
    adj: list[list[tuple[int, Weight]]] = field(init=False)

    def __post_init__(self) -> None:
        if self.n < 1:
            raise ValueError("a graph needs at least one vertex")
        self.adj = [[] for _ in range(self.n)]
        for e in self.edges:
            self._check_vertex(e.u)
            self._check_vertex(e.v)
            self.adj[e.u].append((e.v, e.w))

    @property
    def m(self) -> int:
        """Number of edges."""
        return len(self.edges)

    def has_negative_weight(self) -> bool:
        """True if any edge has a negative weight (Dijkstra's results can't be trusted then)."""
        return any(e.w < 0 for e in self.edges)

    def _check_vertex(self, x: int) -> None:
        if not 0 <= x < self.n:
            raise ValueError(f"vertex {x} is out of range (graph has {self.n} vertices)")


def _parse_int(token: str, what: str, line: int) -> int:
    try:
        return int(token)
    except ValueError:
        raise GraphFormatError(f"{what} must be a whole number, got {token!r}", line) from None


def _parse_weight(token: str, line: int) -> Weight:
    try:
        return int(token)
    except ValueError:
        pass
    try:
        value = float(token)
    except ValueError:
        raise GraphFormatError(f"weight must be a number, got {token!r}", line) from None
    if math.isinf(value) or math.isnan(value):
        raise GraphFormatError(f"weight must be a finite number, got {token!r}", line)
    return value


def parse_graph(text: str) -> Graph:
    """Parse graph-file text into a :class:`Graph`. Raises :class:`GraphFormatError` on bad input."""
    lines = [
        (number, raw.split())
        for number, raw in enumerate(text.splitlines(), start=1)
        if raw.strip() and not raw.lstrip().startswith("#")
    ]
    if not lines:
        raise GraphFormatError("file is empty: expected a header line 'n m'")

    header_line, header = lines[0]
    if len(header) != 2:
        raise GraphFormatError(
            f"header must have 2 numbers (vertices, edges), got {len(header)}", header_line
        )
    n = _parse_int(header[0], "vertex count", header_line)
    m = _parse_int(header[1], "edge count", header_line)
    if n < 1:
        raise GraphFormatError(f"vertex count must be at least 1, got {n}", header_line)
    if m < 0:
        raise GraphFormatError(f"edge count can't be negative, got {m}", header_line)

    edge_lines = lines[1:]
    if len(edge_lines) != m:
        where = edge_lines[m][0] if len(edge_lines) > m else None
        raise GraphFormatError(f"header says {m} edges but the file has {len(edge_lines)} edge lines", where)

    edges: list[Edge] = []
    for number, tokens in edge_lines:
        if len(tokens) != 3:
            raise GraphFormatError(f"edge must have 3 values (from, to, weight), got {len(tokens)}", number)
        u = _parse_int(tokens[0], "'from' vertex", number)
        v = _parse_int(tokens[1], "'to' vertex", number)
        for x in (u, v):
            if not 0 <= x < n:
                raise GraphFormatError(
                    f"vertex {x} is out of range (graph has {n} vertices: 0 to {n - 1})", number
                )
        edges.append(Edge(u, v, _parse_weight(tokens[2], number)))

    return Graph(n, edges)


def format_graph(graph: Graph, comment: str | None = None) -> str:
    """Graph as text in the standard file format (the inverse of :func:`parse_graph`)."""
    lines = [f"# {line}" for line in comment.splitlines()] if comment else []
    lines.append(f"{graph.n} {graph.m}")
    lines.extend(f"{e.u} {e.v} {e.w}" for e in graph.edges)
    return "\n".join(lines) + "\n"


def write_graph(graph: Graph, path: str | Path, comment: str | None = None) -> None:
    """Write a graph file in the standard format."""
    Path(path).write_text(format_graph(graph, comment), encoding="utf-8")


def read_graph(path: str | Path) -> Graph:
    """Read a graph file from disk. Raises FileNotFoundError or :class:`GraphFormatError`."""
    return parse_graph(Path(path).read_text(encoding="utf-8"))
