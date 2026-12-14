"""Draw the report's figures from results.json.

python -m benchmarks.plots                       # reads benchmarks/results/results.json
python -m benchmarks.plots --results path/to/results.json --output path/to/plots
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no window: write files only
import matplotlib.pyplot as plt  # noqa: E402

from benchmarks.run import RESULTS_DIR  # noqa: E402

ALGO_STYLE = {
    "dijkstra-heap": {"label": "Dijkstra (binary heap)", "color": "#1f77b4", "marker": "o"},
    "dijkstra-array": {"label": "Dijkstra (array)", "color": "#ff7f0e", "marker": "s"},
    "bellman-ford": {"label": "Bellman–Ford", "color": "#2ca02c", "marker": "^"},
}


def _series(rows, family, algorithm, x, y):
    pts = [
        (r[x], r[y])
        for r in rows
        if r["family"] == family
        and r["algorithm"] == algorithm
        and r[y] is not None
        and r["status"] != "over_limit"
    ]
    pts.sort()
    return [p[0] for p in pts], [p[1] for p in pts]


def _line_plot(rows, family, x, y, title, xlabel, ylabel, path, logx=False, logy=True, algorithms=None):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    plotted = False
    for name in algorithms or ALGO_STYLE:
        xs, ys = _series(rows, family, name, x, y)
        if xs:
            style = ALGO_STYLE[name]
            ax.plot(xs, ys, marker=style["marker"], color=style["color"], label=style["label"])
            plotted = True
    if not plotted:
        plt.close(fig)
        return None
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def _work(row) -> float | None:
    """Total basic operations, comparable across algorithms."""
    keys = ("relaxations", "scans", "heap_pushes", "heap_pops")
    values = [row[k] for k in keys if row.get(k) is not None]
    return sum(values) if values else None


def draw_all(results_path: Path, out_dir: Path) -> list[Path]:
    data = json.loads(results_path.read_text(encoding="utf-8"))
    rows = data["results"]
    for r in rows:
        r["work"] = _work(r)
        r["density_pct"] = r["density"] * 100 if r["density"] is not None else None
    out_dir.mkdir(parents=True, exist_ok=True)
    ops = "relaxations + scans + heap operations"
    figures = [
        # (file, family, x column, y column, title, x label, y label)
        ("time_sparse", "sparse", "vertices", "median_ms",
         "Running time, sparse graphs (4 edges per vertex)", "vertices (V)", "median time (ms)"),
        ("time_dense", "dense", "vertices", "median_ms",
         "Running time, dense graphs (50% of pairs)", "vertices (V)", "median time (ms)"),
        ("time_density_sweep", "density_sweep", "density_pct", "median_ms",
         "Running time vs density (V = 1000)", "density (% of all pairs)", "median time (ms)"),
        ("operations_sparse", "sparse", "vertices", "work",
         "Basic operations, sparse graphs", "vertices (V)", ops),
        ("operations_dense", "dense", "vertices", "work",
         "Basic operations, dense graphs", "vertices (V)", ops),
        ("memory_sparse", "sparse", "vertices", "peak_memory_kb",
         "Peak memory during the algorithm, sparse graphs", "vertices (V)", "peak memory (KB)"),
        ("time_adverse", "adverse", "vertices", "median_ms",
         "Adverse edge ordering (Bellman–Ford worst case)", "vertices (V)", "median time (ms)"),
    ]  # fmt: skip
    made = [
        _line_plot(rows, family, x, y, title, xlabel, ylabel, out_dir / f"{name}.png", logx=True)
        for name, family, x, y, title, xlabel, ylabel in figures
    ]

    # Bellman-Ford: random order vs adverse order (rounds needed)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for family, label, color in (
        ("sparse", "random edge order", "#2ca02c"),
        ("adverse", "adverse edge order", "#d62728"),
    ):
        xs, ys = _series(rows, family, "bellman-ford", "vertices", "rounds")
        if xs:
            ax.plot(xs, ys, marker="^", color=color, label=label)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Bellman–Ford rounds: random vs adverse edge order")
    ax.set_xlabel("vertices (V)")
    ax.set_ylabel("rounds (passes over all edges)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = out_dir / "bellman_ford_rounds.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    made.append(path)
    return [p for p in made if p is not None]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m benchmarks.plots", description="Draw the report's figures."
    )
    parser.add_argument("--results", type=Path, default=RESULTS_DIR / "results.json")
    parser.add_argument("--output", type=Path, default=RESULTS_DIR / "plots")
    args = parser.parse_args(argv)
    for path in draw_all(args.results, args.output):
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
