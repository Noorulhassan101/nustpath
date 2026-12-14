"""Registry of the three algorithms by their command-line names."""

from __future__ import annotations

from collections.abc import Callable

from core.bellman_ford import bellman_ford
from core.dijkstra_array import dijkstra_array
from core.dijkstra_heap import dijkstra_heap
from core.graph import Graph
from core.result import SSSPResult

Algorithm = Callable[[Graph, int], SSSPResult]

ALGORITHMS: dict[str, Algorithm] = {
    "dijkstra-heap": dijkstra_heap,
    "dijkstra-array": dijkstra_array,
    "bellman-ford": bellman_ford,
}

# Algorithms whose answers can't be trusted on negative weights.
REQUIRES_NON_NEGATIVE = {"dijkstra-heap", "dijkstra-array"}
