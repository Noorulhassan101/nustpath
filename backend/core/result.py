"""The result format shared by all three shortest-path algorithms."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from core.graph import Weight

INF = math.inf


@dataclass
class SSSPResult:
    """What every algorithm returns.

    - ``dist[v]``: shortest distance from ``source`` to ``v`` (``math.inf`` if unreachable).
    - ``pred[v]``: the vertex before ``v`` on a shortest path
      (``None`` for the source and unreachable vertices).
    - ``counts``: machine-independent operation counts; the keys depend on the algorithm.
    - ``negative_cycle``: Bellman-Ford only. The vertices of a negative cycle reachable from the source,
      in cycle order; when set, ``dist`` and ``pred`` are not meaningful.
    """

    algorithm: str
    source: int
    dist: list[Weight]
    pred: list[int | None]
    counts: dict[str, int] = field(default_factory=dict)
    negative_cycle: list[int] | None = None
    trace: list[dict] | None = None  # step-by-step changes, only from core.trace (for animations)

    @property
    def has_negative_cycle(self) -> bool:
        return self.negative_cycle is not None

    def path_to(self, v: int) -> list[int] | None:
        """The shortest path from the source to ``v`` as a list of vertices.

        Returns ``None`` if ``v`` is unreachable.
        """
        if self.has_negative_cycle:
            raise ValueError("shortest paths are undefined: a negative cycle is reachable from the source")
        if not 0 <= v < len(self.dist):
            raise ValueError(f"vertex {v} is out of range (graph has {len(self.dist)} vertices)")
        if self.dist[v] == INF:
            return None
        path = [v]
        while path[-1] != self.source:
            prev = self.pred[path[-1]]
            if prev is None or len(path) > len(self.dist):  # guards against a broken predecessor chain
                raise RuntimeError(f"predecessor chain from {v} does not reach the source")
            path.append(prev)
        path.reverse()
        return path
