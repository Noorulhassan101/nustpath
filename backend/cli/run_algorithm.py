"""Command-line entry point.

Course standard form:
    run_algorithm --algorithm <name> --input <file> [--source <vertex>] [--all]
"""

from __future__ import annotations

import argparse
import math
import sys
import time

from core.algorithms import ALGORITHMS, REQUIRES_NON_NEGATIVE
from core.graph import GraphFormatError, read_graph
from core.result import SSSPResult

FULL_TABLE_LIMIT = 20  # graphs up to this many vertices print every vertex by default
NEGATIVE_WARNING = "Warning: this graph has negative costs. Dijkstra's results can't be trusted."


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_algorithm",
        description="Single-source shortest paths: Dijkstra (heap), Dijkstra (array), Bellman-Ford.",
    )
    parser.add_argument(
        "--algorithm", required=True, choices=tuple(ALGORITHMS), help="which algorithm to run"
    )
    parser.add_argument(
        "--input",
        required=True,
        metavar="FILE",
        help="graph file: vertex count, edge count, then one edge per line",
    )
    parser.add_argument("--source", type=int, default=0, metavar="VERTEX", help="source vertex (default: 0)")
    parser.add_argument(
        "--all",
        action="store_true",
        help=f"print every vertex even if the graph has more than {FULL_TABLE_LIMIT}",
    )
    return parser


def fmt_number(x: float) -> str:
    """Distances as people read them: 7, 2.5, -1, inf."""
    if x == math.inf:
        return "inf"
    if isinstance(x, float):
        if x.is_integer():
            return str(int(x))
        return f"{x:.4f}".rstrip("0").rstrip(".")
    return str(x)


def fmt_route(result: SSSPResult, v: int) -> str:
    try:
        path = result.path_to(v)
    except RuntimeError:  # Dijkstra on negative weights can leave a looping predecessor chain
        return "(no valid route: predecessors loop)"
    return " -> ".join(map(str, path)) if path is not None else "-"


def print_table(result: SSSPResult) -> None:
    n = len(result.dist)
    rows = [(str(v), fmt_number(result.dist[v]), fmt_route(result, v)) for v in range(n)]
    w_v = max(len("Vertex"), *(len(r[0]) for r in rows))
    w_d = max(len("Distance"), *(len(r[1]) for r in rows))
    print(f"{'Vertex':>{w_v}}  {'Distance':>{w_d}}  Route")
    for vertex, distance, route in rows:
        print(f"{vertex:>{w_v}}  {distance:>{w_d}}  {route}")


def print_summary(result: SSSPResult, show_all: bool) -> None:
    n = len(result.dist)
    reachable = [v for v in range(n) if result.dist[v] != math.inf]
    if show_all or n <= FULL_TABLE_LIMIT:
        print()
        print_table(result)
    print()
    print(f"Reachable:  {len(reachable)} of {n} vertices")
    if n > FULL_TABLE_LIMIT and not show_all:
        far = max(reachable, key=lambda v: (result.dist[v], -v))
        try:
            hops = f", {len(result.path_to(far)) - 1} hops"
        except RuntimeError:
            hops = ""
        print(f"Farthest:   vertex {far} (distance {fmt_number(result.dist[far])}{hops})")
        print("            (use --all to print every vertex)")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        graph = read_graph(args.input)
    except FileNotFoundError:
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 1
    except GraphFormatError as exc:
        print(f"error: {args.input}: {exc}", file=sys.stderr)
        return 1

    if not 0 <= args.source < graph.n:
        print(
            f"error: source vertex {args.source} is out of range "
            f"(graph has {graph.n} vertices: 0 to {graph.n - 1})",
            file=sys.stderr,
        )
        return 1

    if args.algorithm in REQUIRES_NON_NEGATIVE and graph.has_negative_weight():
        print(NEGATIVE_WARNING)
        print()

    algorithm = ALGORITHMS[args.algorithm]
    start = time.perf_counter()
    result = algorithm(graph, args.source)
    elapsed_ms = (time.perf_counter() - start) * 1000

    ops = ", ".join(f"{name}={value}" for name, value in result.counts.items())
    print(f"Algorithm:  {result.algorithm}")
    print(f"Input:      {args.input} ({graph.n} vertices, {graph.m} edges)")
    print(f"Source:     {args.source}")
    print(f"Time:       {elapsed_ms:.3f} ms")
    print(f"Operations: {ops}")

    if result.has_negative_cycle:
        cycle = result.negative_cycle + result.negative_cycle[:1]
        print()
        print(f"Negative cycle detected: {' -> '.join(map(str, cycle))}")
        print("Shortest paths are not defined when a negative cycle is reachable from the source.")
        return 0

    print_summary(result, args.all)
    return 0


if __name__ == "__main__":
    sys.exit(main())
