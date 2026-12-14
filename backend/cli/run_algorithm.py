"""Command-line entry point.

Course standard form:
    run_algorithm --algorithm <name> --input <file> [--source <vertex>]
"""

import argparse
import sys

from core.graph import GraphFormatError, read_graph

ALGORITHMS = ("dijkstra-heap", "dijkstra-array", "bellman-ford")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_algorithm",
        description="Single-source shortest paths: Dijkstra (heap), Dijkstra (array), Bellman-Ford.",
    )
    parser.add_argument("--algorithm", required=True, choices=ALGORITHMS,
                        help="which algorithm to run")
    parser.add_argument("--input", required=True, metavar="FILE",
                        help="graph file: vertex count, edge count, then one edge per line")
    parser.add_argument("--source", type=int, default=0, metavar="VERTEX",
                        help="source vertex (default: 0)")
    return parser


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
        print(f"error: source vertex {args.source} is out of range "
              f"(graph has {graph.n} vertices: 0 to {graph.n - 1})", file=sys.stderr)
        return 1

    print(f"Algorithm: {args.algorithm}")
    print(f"Input:     {args.input} ({graph.n} vertices, {graph.m} edges)")
    print(f"Source:    {args.source}")
    print("Algorithm not implemented yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
