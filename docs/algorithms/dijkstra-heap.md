# Dijkstra's algorithm with a binary heap

Code: `backend/core/dijkstra_heap.py`

## Idea

The same greedy idea as the array version (settle the closest unsettled vertex, relax its edges), but the
closest vertex is found with a **binary min-heap** instead of scanning every vertex. The graph is an
**adjacency list**, so each vertex's outgoing edges are found directly.

## Pseudocode

```
DIJKSTRA-HEAP(G, s)
  for each vertex v:  dist[v] = ∞;  pred[v] = NIL;  settled[v] = false
  dist[s] = 0
  H = [(0, s)]                                         // min-heap of (distance, vertex)
  while H is not empty:
      (d, u) = POP-MIN(H)
      if settled[u]:  continue                         // outdated entry: lazy deletion
      settled[u] = true
      for each edge (u, v, w) in adj[u]:
          if d + w < dist[v]:
              dist[v] = d + w;  pred[v] = u
              PUSH(H, (dist[v], v))                    // instead of decrease-key
  return dist, pred
```

## Lazy deletion instead of decrease-key

Python's `heapq` cannot lower the key of an entry already in the heap. Instead, whenever `dist[v]` improves we
push a **new** entry `(dist[v], v)` and leave the old one in place. When an entry is popped for a vertex that is
already settled, it is outdated and skipped. Correctness is unaffected: the first time a vertex is popped, it is
popped with its smallest distance.

## Why it is correct

It settles vertices in exactly the order the array version does (closest unsettled first; the heap only finds
that vertex faster), so the same invariant and proof apply: with non-negative weights, when a vertex is settled
its distance is final. See `dijkstra-array.md`. With a negative edge the proof breaks in the same place, and the
answer can be wrong (`backend/data/samples/dijkstra_fails.txt` shows it).

## Complexity

| Part | Cost | Why |
| --- | --- | --- |
| Pushes | at most E + 1 | one for the source, at most one per successful relaxation |
| Pops | at most E + 1 | every pushed entry is popped once |
| Each heap operation | O(log E) = O(log V) | the heap holds at most E + 1 entries, and log E ≤ log V² = 2 log V |
| Relaxations | O(E) | each settled vertex relaxes each outgoing edge once |
| **Total time** | **O((V + E) log V)** | V settle steps plus O(E) heap operations of O(log V) each |
| **Extra space** | **O(V + E)** | arrays of size V, heap of up to E + 1 entries |

On **sparse** graphs (E ≈ cV) this is O(V log V), far better than O(V²). On **dense** graphs (E ≈ V²) it becomes
O(V² log V), worse than the array version, which is the trade-off the experiments measure.

## Operation counts reported

- `heap_pushes`, `heap_pops`: counted where they happen (each sits next to an O(log V) heap operation, so the
  count costs almost nothing). They are always equal, because the loop runs until the heap is empty.
- `relaxations`: derived after the run as the sum of out-degrees of settled vertices (at most E).

`heap_pushes − (number of settled vertices)` is the number of outdated entries created by lazy deletion.
