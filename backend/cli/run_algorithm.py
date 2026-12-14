"""Command-line entry point.

Course standard form:
    run_algorithm --algorithm <name> --input <file> [--source <vertex>]
"""

import argparse
import sys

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
    print(f"Algorithm: {args.algorithm}")
    print(f"Input:     {args.input}")
    print(f"Source:    {args.source}")
    print("Not implemented yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
