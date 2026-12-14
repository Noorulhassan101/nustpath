"""Measure one algorithm on one graph: median time, peak memory, operation counts, correctness status.

Method
------
- 2 warm-up runs, then ``reps`` timed runs with ``time.perf_counter``; the garbage collector is paused
  during each timed run. Only the algorithm call is timed (no generation, loading or plotting).
- Peak memory comes from one extra run with ``tracemalloc`` on. tracemalloc slows Python down, so it is
  never on during timed runs.
- If any single run takes longer than ``time_limit_s``, the configuration is recorded as ``over_limit``
  and its remaining runs are skipped.
- The result is checked against a trusted reference (Bellman-Ford): ``wrong_answer`` if the distances
  differ or a negative cycle is missed; otherwise ``ok``.
"""

from __future__ import annotations

import gc
import statistics
import time
import tracemalloc
from dataclasses import dataclass, field

from core.algorithms import ALGORITHMS
from core.graph import Graph
from core.result import SSSPResult

WARMUPS = 2
REPS = 10
TIME_LIMIT_S = 60.0
COUNT_KEYS = ("relaxations", "scans", "heap_pushes", "heap_pops", "rounds")


@dataclass
class Measurement:
    algorithm: str
    status: str  # "ok" | "wrong_answer" | "over_limit"
    runs: int
    median_ms: float | None = None
    min_ms: float | None = None
    max_ms: float | None = None
    peak_memory_kb: float | None = None
    counts: dict[str, int] = field(default_factory=dict)


def _timed(algorithm, graph: Graph, source: int) -> tuple[float, SSSPResult]:
    gc.collect()
    gc.disable()
    try:
        start = time.perf_counter()
        result = algorithm(graph, source)
        elapsed = time.perf_counter() - start
    finally:
        gc.enable()
    return elapsed, result


def _peak_memory_kb(algorithm, graph: Graph, source: int) -> float:
    gc.collect()
    tracemalloc.start()
    try:
        algorithm(graph, source)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak / 1024


def check(result: SSSPResult, reference: SSSPResult) -> str:
    """'ok' if the result agrees with the trusted reference, else 'wrong_answer'."""
    if reference.has_negative_cycle:
        return "ok" if result.has_negative_cycle else "wrong_answer"
    return "ok" if result.dist == reference.dist else "wrong_answer"


def measure(
    name: str,
    graph: Graph,
    reference: SSSPResult,
    source: int = 0,
    reps: int = REPS,
    warmups: int = WARMUPS,
    time_limit_s: float = TIME_LIMIT_S,
) -> Measurement:
    algorithm = ALGORITHMS[name]
    times: list[float] = []
    result = None
    for i in range(warmups + reps):
        elapsed, result = _timed(algorithm, graph, source)
        if elapsed > time_limit_s:
            return Measurement(name, "over_limit", runs=len(times), counts=dict(result.counts))
        if i >= warmups:
            times.append(elapsed)

    ms = [t * 1000 for t in times]
    return Measurement(
        algorithm=name,
        status=check(result, reference),
        runs=len(ms),
        median_ms=statistics.median(ms),
        min_ms=min(ms),
        max_ms=max(ms),
        peak_memory_kb=_peak_memory_kb(algorithm, graph, source),
        counts=dict(result.counts),
    )
