"""Write a generated graph to a file in the standard format.

python -m benchmarks.generate --family sparse --vertices 500 --seed 1 --output sparse_500.txt
python -m benchmarks.generate --family dense --vertices 200 --density 0.25 --seed 7 --output d.txt
"""

from __future__ import annotations

import argparse
import sys

from benchmarks.generators import FAMILIES, generate
from core.graph import write_graph


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m benchmarks.generate", description=__doc__.split("\n")[0])
    parser.add_argument("--family", required=True, choices=FAMILIES)
    parser.add_argument("--vertices", required=True, type=int)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--density", type=float, default=0.5, help="dense family only (default 0.5)")
    parser.add_argument("--output", required=True, metavar="FILE")
    args = parser.parse_args(argv)

    if args.vertices < 1:
        parser.error("--vertices must be at least 1")
    try:
        graph = generate(args.family, args.vertices, args.seed, args.density)
    except ValueError as exc:
        parser.error(str(exc))
    comment = f"{args.family} graph, {args.vertices} vertices, seed {args.seed}"
    if args.family == "dense":
        comment += f", density {args.density}"
    write_graph(graph, args.output, comment)
    print(f"Wrote {args.output}: {graph.n} vertices, {graph.m} edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
