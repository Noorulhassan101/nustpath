"""Run the full experiment plan and save results.

    python -m benchmarks.run              # full plan (about 20-40 minutes), writes benchmarks/results/
    python -m benchmarks.run --quick      # tiny plan for a fast check
    python -m benchmarks.run --families sparse dense

Outputs (in --output, default backend/benchmarks/results/):
    results.csv   one row per (configuration, algorithm)
    results.json  the same rows plus run details (machine, versions, date, repetitions, seeds)
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import sys
import time
import zlib
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

from benchmarks import generators
from benchmarks.harness import COUNT_KEYS, REPS, TIME_LIMIT_S, WARMUPS, measure
from core.algorithms import ALGORITHMS
from core.bellman_ford import bellman_ford
from core.dijkstra_heap import dijkstra_heap

RESULTS_DIR = Path(__file__).resolve().parent / "results"
NEGATIVE_FAMILIES = {"negative_edges", "negative_cycle"}

# The experiment plan agreed for the project (see docs/PRD.md, decision log).
FULL_PLAN = {
    "sparse": [(n, None) for n in (100, 250, 500, 1000, 2000, 3500, 5000)],
    "dense": [(n, 0.5) for n in (100, 250, 500, 1000, 1500, 2000)],
    "density_sweep": [(1000, d) for d in (0.005, 0.01, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0)],
    "negative_edges": [(n, None) for n in (100, 250, 500, 1000, 2000)],
    "negative_cycle": [(n, None) for n in (100, 250, 500, 1000, 2000)],
    "adverse": [(n, None) for n in (100, 250, 500, 1000, 2000)],
}
QUICK_PLAN = {
    "sparse": [(50, None), (100, None)],
    "dense": [(50, 0.5)],
    "density_sweep": [(60, 0.1), (60, 1.0)],
    "negative_edges": [(50, None)],
    "negative_cycle": [(50, None)],
    "adverse": [(50, None)],
}

CSV_FIELDS = [
    "family", "vertices", "edges", "density", "seed", "algorithm", "status", "runs",
    "median_ms", "min_ms", "max_ms", "peak_memory_kb", *COUNT_KEYS,
]  # fmt: skip


@dataclass(frozen=True)
class Config:
    family: str
    n: int
    density: float | None

    @property
    def seed(self) -> int:
        """Stable seed derived from the configuration, so every run builds the same graph."""
        return zlib.crc32(f"{self.family}-{self.n}-{self.density}".encode())

    def build(self):
        generator_family = "dense" if self.family == "density_sweep" else self.family
        return generators.generate(generator_family, self.n, self.seed, self.density or 0.5)


def environment(reps: int, warmups: int, time_limit_s: float) -> dict:
    def version(pkg: str) -> str:
        try:
            return metadata.version(pkg)
        except metadata.PackageNotFoundError:
            return "not installed"

    return {
        "date_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "machine": platform.machine(),
        "processor": platform.processor() or "unknown",
        "cpu_count": os.cpu_count(),
        "os": platform.platform(),
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "libraries": {pkg: version(pkg) for pkg in ("networkx", "matplotlib")},
        "repetitions": reps,
        "warmups": warmups,
        "time_limit_s": time_limit_s,
        "timer": "time.perf_counter (median of repetitions; GC paused during timed runs)",
        "memory": "tracemalloc peak, measured in one separate untimed run",
    }


def run_plan(plan: dict, reps: int, warmups: int, time_limit_s: float, log=print) -> list[dict]:
    rows: list[dict] = []
    total = sum(len(v) for v in plan.values())
    done = 0
    for family, configs in plan.items():
        over_limit: set[str] = set()  # once an algorithm is over the limit, larger sizes are skipped too
        for n, density in configs:
            done += 1
            cfg = Config(family, n, density)
            graph = cfg.build()
            # Trusted reference: Bellman-Ford on negative families, the heap version otherwise.
            reference = bellman_ford(graph) if family in NEGATIVE_FAMILIES else dijkstra_heap(graph)
            log(f"[{done}/{total}] {family} n={n} m={graph.m}" + (f" density={density}" if density else ""))
            for name in ALGORITHMS:
                if name in over_limit:
                    m_status, m = "over_limit", None
                else:
                    m = measure(name, graph, reference, reps=reps, warmups=warmups, time_limit_s=time_limit_s)
                    m_status = m.status
                    if m.status == "over_limit":
                        over_limit.add(name)
                row = {
                    "family": family,
                    "vertices": n,
                    "edges": graph.m,
                    "density": density if density is not None else round(graph.m / (n * (n - 1)), 6),
                    "seed": cfg.seed,
                    "algorithm": name,
                    "status": m_status,
                    "runs": m.runs if m else 0,
                    "median_ms": round(m.median_ms, 4) if m and m.median_ms is not None else None,
                    "min_ms": round(m.min_ms, 4) if m and m.min_ms is not None else None,
                    "max_ms": round(m.max_ms, 4) if m and m.max_ms is not None else None,
                    "peak_memory_kb": round(m.peak_memory_kb, 1)
                    if m and m.peak_memory_kb is not None
                    else None,
                }
                for key in COUNT_KEYS:
                    row[key] = m.counts.get(key) if m else None
                rows.append(row)
                shown = f"{row['median_ms']:.2f} ms" if row["median_ms"] is not None else "-"
                log(f"      {name:15s} {shown:>12s}  {m_status}")
    return rows


def save(rows: list[dict], env: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    payload = {"environment": env, "results": rows}
    (out_dir / "results.json").write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m benchmarks.run", description="Run the experiment plan.")
    parser.add_argument("--quick", action="store_true", help="tiny plan for a fast check")
    parser.add_argument("--families", nargs="+", choices=list(FULL_PLAN), help="run only these families")
    parser.add_argument("--reps", type=int, default=REPS)
    parser.add_argument("--warmups", type=int, default=WARMUPS)
    parser.add_argument("--time-limit", type=float, default=TIME_LIMIT_S, help="seconds per single run")
    parser.add_argument("--output", type=Path, default=RESULTS_DIR)
    args = parser.parse_args(argv)

    plan = dict(QUICK_PLAN if args.quick else FULL_PLAN)
    if args.families:
        plan = {f: plan[f] for f in args.families}

    started = time.perf_counter()
    rows = run_plan(plan, args.reps, args.warmups, args.time_limit)
    env = environment(args.reps, args.warmups, args.time_limit)
    env["plan"] = "quick" if args.quick else "full"
    env["total_seconds"] = round(time.perf_counter() - started, 1)
    save(rows, env, args.output)
    print(f"Saved {len(rows)} rows to {args.output} in {env['total_seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
