"""Bellman-Ford algorithm with negative-cycle detection: O(V * E) time, O(V) extra space.

Pseudocode
----------
    dist[v] = inf for all v;  dist[s] = 0
    repeat up to |V| - 1 times:                        # relaxation rounds
        changed = false
        for each edge (u, v, w) in the edge list:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w;  pred[v] = u;  changed = true
        if not changed: stop early                     # distances are final
    if the last round still changed something:         # one extra round: detection
        for each edge (u, v, w):
            if dist[u] + w < dist[v]:
                a negative cycle is reachable from s; recover it from pred and report it

Early stop and the extra round
------------------------------
If a round changes nothing, no later round can change anything either, so the distances are final and
no negative cycle is reachable. The extra detection round is therefore only needed when all |V| - 1
rounds ran and the last one still made a change; skipping it otherwise gives exactly the same answer.

Recovering the cycle
--------------------
When edge (u, v) can still be relaxed after |V| - 1 rounds, set pred[v] = u and walk back |V| steps
along pred from v. A walk of |V| steps must repeat a vertex, so it ends inside the cycle; following pred
from there until we return lists the cycle. It is reported in forward (edge) order.

Operation counts (derived)
--------------------------
- ``rounds``: passes over the edge list, including the detection round if it ran.
- ``relaxations``: edges examined. Every relaxation round examines all E edges; the detection round
  stops at the first edge that proves a cycle. So ``relaxations <= rounds * E <= V * E``.

Unreachable vertices are skipped (``dist[u] = inf``), so only cycles reachable from the source count.
"""

from __future__ import annotations

from core.graph import Graph
from core.result import INF, SSSPResult

NAME = "bellman-ford"


def _recover_cycle(pred: list[int | None], start: int, n: int) -> list[int]:
    x = start
    for _ in range(n):  # n steps back along pred are guaranteed to land inside the cycle
        prev = pred[x]
        if prev is None:  # cannot happen for a real cycle; kept as a safety net
            raise RuntimeError("predecessor chain ended before reaching the negative cycle")
        x = prev
    cycle = [x]
    y = pred[x]
    while y != x:
        cycle.append(y)
        y = pred[y]
    cycle.reverse()  # pred walks backwards; reverse to get the edge direction u -> v
    return cycle


def bellman_ford(graph: Graph, source: int = 0) -> SSSPResult:
    n, m = graph.n, graph.m
    if not 0 <= source < n:
        raise ValueError(f"source vertex {source} is out of range (graph has {n} vertices: 0 to {n - 1})")

    edges = graph.edges  # read in place: no copy, so extra space stays O(V)
    dist: list = [INF] * n
    pred: list[int | None] = [None] * n
    dist[source] = 0

    rounds = 0
    changed = True  # with n = 1 there are no relaxation rounds, but a negative self-loop must be detected
    for _ in range(n - 1):
        rounds += 1
        changed = False
        for e in edges:
            du = dist[e.u]
            if du != INF and du + e.w < dist[e.v]:
                dist[e.v] = du + e.w
                pred[e.v] = e.u
                changed = True
        if not changed:
            break
    relaxations = rounds * m

    negative_cycle = None
    if changed:  # all n - 1 rounds ran and the last still changed something: run the detection round
        rounds += 1
        for i, e in enumerate(edges):
            du = dist[e.u]
            if du != INF and du + e.w < dist[e.v]:
                relaxations += i + 1
                pred[e.v] = e.u
                negative_cycle = _recover_cycle(pred, e.v, n)
                break
        else:
            relaxations += m

    return SSSPResult(
        algorithm=NAME,
        source=source,
        dist=dist,
        pred=pred,
        counts={"relaxations": relaxations, "rounds": rounds},
        negative_cycle=negative_cycle,
    )
