"""Tests specific to Dijkstra with a binary heap: lazy deletion and operation counts."""

from heapq import heappop, heappush
from pathlib import Path

import pytest

from core.dijkstra_heap import dijkstra_heap
from core.graph import Graph, parse_graph, read_graph
from core.result import INF
from tests.helpers import random_graph

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def instrumented_counts(graph: Graph, source: int) -> dict:
    """Reference implementation that counts every operation inside the loops."""
    dist = [INF] * graph.n
    settled = [False] * graph.n
    dist[source] = 0
    heap = [(0, source)]
    relaxations, pushes, pops = 0, 1, 0
    while heap:
        d, u = heappop(heap)
        pops += 1
        if settled[u]:
            continue
        settled[u] = True
        for v, w in graph.adj[u]:
            relaxations += 1
            if d + w < dist[v]:
                dist[v] = d + w
                heappush(heap, (d + w, v))
                pushes += 1
    return {"relaxations": relaxations, "heap_pushes": pushes, "heap_pops": pops}


@pytest.mark.parametrize(
    "n, m, seed", [(1, 0, 0), (5, 0, 1), (10, 30, 2), (40, 100, 3), (60, 1500, 4), (150, 300, 5)]
)
def test_counts_match_instrumented(n, m, seed):
    g = random_graph(n, m, seed)
    assert dijkstra_heap(g, 0).counts == instrumented_counts(g, 0)


def test_counts_on_small_sample():
    r = dijkstra_heap(read_graph(SAMPLES / "small.txt"), 0)
    # 7 edges relaxed once each; 7 pushes (source + 6 improvements), every entry popped once
    assert r.counts == {"relaxations": 7, "heap_pushes": 7, "heap_pops": 7}


def test_lazy_deletion_skips_outdated_entries():
    # Vertex 2 is first reached at distance 10, then improved to 2: two entries pushed, the old one skipped.
    g = parse_graph("3 3\n0 2 10\n0 1 1\n1 2 1\n")
    r = dijkstra_heap(g, 0)
    assert r.dist == [0, 1, 2]
    assert r.counts["heap_pushes"] == 4  # source, 2@10, 1@1, 2@2
    assert r.counts["heap_pops"] == 4  # the outdated 2@10 is popped and skipped
    assert r.counts["relaxations"] == 3


def test_pops_equal_pushes():
    """Every pushed entry is eventually popped (the loop runs until the heap is empty)."""
    g = random_graph(80, 400, 7)
    c = dijkstra_heap(g, 0).counts
    assert c["heap_pops"] == c["heap_pushes"]
