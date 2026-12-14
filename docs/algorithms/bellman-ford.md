# Bellman–Ford algorithm

Code: `backend/core/bellman_ford.py`

## Idea

Relax **every edge** in the graph, over and over. After round *k*, every vertex whose shortest path uses at most
*k* edges has its correct distance. A shortest path without cycles uses at most V − 1 edges, so V − 1 rounds are
enough. If a further round can still improve a distance, the graph has a **negative cycle** reachable from the
source. The graph is a plain **edge list**.

## Pseudocode

```
BELLMAN-FORD(G, s)
  for each vertex v:  dist[v] = ∞;  pred[v] = NIL
  dist[s] = 0
  changed = true
  repeat |V| − 1 times:
      changed = false
      for each edge (u, v, w):
          if dist[u] + w < dist[v]:
              dist[v] = dist[u] + w;  pred[v] = u;  changed = true
      if not changed:  break                           // early stop: nothing can change any more
  if changed:                                          // extra round
      for each edge (u, v, w):
          if dist[u] + w < dist[v]:
              pred[v] = u
              return NEGATIVE-CYCLE(walk back |V| steps from v along pred, then list the loop)
  return dist, pred
```

## Why it is correct

**Claim:** after round *k*, `dist[v] ≤` the length of the shortest path from `s` to `v` that uses at most *k*
edges.

*Proof by induction on k.* For k = 0 only `s` is reachable with 0 edges and `dist[s] = 0`. Suppose it holds after
round k − 1. Take a shortest path to `v` with at most k edges, whose last edge is `(u, v)`. Its prefix to `u` uses
at most k − 1 edges, so `dist[u]` is at most the prefix length after round k − 1. In round k, edge `(u, v)` is
relaxed, so `dist[v] ≤ dist[u] + w(u, v) ≤` the path's length. ∎

Distances never go below the true shortest distance (each `dist[v]` is always the length of some real path), so
with no negative cycle, after V − 1 rounds every distance is exact.

**Detection.** If no negative cycle is reachable, the distances are exact after V − 1 rounds, and no edge can be
relaxed further. Conversely, if a reachable cycle has negative total weight, at least one of its edges always
remains relaxable (summing `dist[v] ≤ dist[u] + w` around the cycle would give `0 ≤ total weight`, a
contradiction). So the extra round finds a relaxable edge exactly when a reachable negative cycle exists.

**Early stop.** If a whole round changes nothing, the next round would see exactly the same distances and also
change nothing, so the answer is final and no negative cycle is reachable. The extra round is then skipped; it
could not find anything.

**Recovering the cycle.** Walking back V steps along `pred` from the vertex found in the extra round must repeat
a vertex, so the walk ends inside the cycle. Following `pred` from there until returning lists the cycle.

## Complexity

| Part | Cost | Why |
| --- | --- | --- |
| Relaxation rounds | at most V − 1 | early stop can end sooner |
| Each round | O(E) | every edge examined once |
| Detection round | O(E) | at most one pass |
| **Total time** | **O(V · E)** | (V − 1 + 1) rounds × E edges |
| **Extra space** | **O(V)** | `dist`, `pred` (the edge list is the input) |

**Best case** (edges listed in path order): one useful round plus one round that sees no change, O(E).
**Worst case** (edges listed in reverse path order): every round fixes only one more vertex, so all V − 1 rounds
run (`test_adverse_ordering_needs_all_rounds`).

It is slower than Dijkstra in general, but it is the only one of the three algorithms that is correct with
negative weights, and the only one that detects negative cycles.

## Operation counts reported

- `rounds`: passes over the edge list, including the detection round if it ran.
- `relaxations`: edges examined, derived as `rounds × E`, except that the detection round stops at the first
  edge proving a cycle. At most V · E.
