# Dijkstra's algorithm with an array

Owner: Muhammad Noor-ul-Hassan · Code: `backend/core/dijkstra_array.py`

## Idea

Keep a set of **settled** vertices whose shortest distance is final. Repeatedly settle the unsettled vertex
with the smallest tentative distance, then **relax** its outgoing edges. In this version the tentative
distances live in a plain array, and the next vertex is found by scanning the whole array; no heap is used.

## Pseudocode

```
DIJKSTRA-ARRAY(G, s)
  for each vertex v:  dist[v] = ∞;  pred[v] = NIL;  settled[v] = false
  dist[s] = 0
  repeat |V| times:
      u = NIL
      for each vertex i:                                   // scan: |V| cells
          if not settled[i] and dist[i] < dist[u]:  u = i
      if u = NIL:  break                                   // the rest is unreachable
      settled[u] = true
      for each edge (u, v, w):                             // relax
          if dist[u] + w < dist[v]:
              dist[v] = dist[u] + w;  pred[v] = u
  return dist, pred
```

## Why it is correct (non-negative weights)

**Invariant:** when a vertex `u` is settled, `dist[u]` equals the true shortest distance δ(s, u).

Suppose not, and let `u` be the first vertex settled with `dist[u] > δ(s, u)`. Take a true shortest path from
`s` to `u`, and let `y` be the first vertex on it that is not yet settled, with `x` its settled predecessor
on the path. When `x` was settled, edge `(x, y)` was relaxed, so `dist[y] ≤ δ(s, x) + w(x, y) = δ(s, y)`.
Because all weights are non-negative, `δ(s, y) ≤ δ(s, u)`. So `dist[y] ≤ δ(s, u) < dist[u]`. But the scan
chose `u` as the unsettled vertex with the smallest distance, so `dist[u] ≤ dist[y]`, a contradiction.

When the loop ends, every reachable vertex has been settled with its correct distance; unreachable vertices
keep `dist = ∞`. Following `pred` from any vertex walks back along a shortest path to `s`.

**Where it breaks:** the step `δ(s, y) ≤ δ(s, u)` needs non-negative weights. With a negative edge, a vertex
can be settled too early and never corrected, so the answer can be wrong. The algorithm does not detect this;
the program warns instead.

## Complexity

| Part | Cost | Why |
| --- | --- | --- |
| Initialisation | O(V) | three arrays of length V |
| Scans | O(V²) | up to V passes, each examining all V cells |
| Relaxations | O(E) | each settled vertex relaxes each outgoing edge once |
| **Total time** | **O(V² + E) = O(V²)** | E ≤ V² in a simple graph (and the scan dominates) |
| **Extra space** | **O(V)** | `dist`, `pred`, `settled` |

The scan costs the same whatever the number of edges, which is why this version is expected to compete with
the heap version on **dense** graphs (E close to V²), where the heap's extra log V per edge adds up.

## Operation counts reported

Counted without slowing the loops (derived after the run):

- `scans = V × (settled + 1)`, or `V × V` if every vertex was settled: cells examined while searching.
- `relaxations = Σ out-degree(u)` over settled vertices: edges examined, at most E.

A test compares these against a version that counts inside the loops, on random graphs.
