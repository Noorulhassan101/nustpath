# Benchmark results

Run on 14 December 2026 · Raw data: `backend/benchmarks/results/results.csv` and `results.json` · Figures:
`backend/benchmarks/results/plots/` · Reproduce: `cd backend && python -m benchmarks.run && python -m benchmarks.plots`

## Main findings

1. **Dijkstra with a binary heap was the fastest algorithm on every non-negative input we tested**, at every
   size and every density, from 0.5% to 100% of all possible edges. The proposal expected the array version to
   compete on dense graphs; on random weights it did not. Its disadvantage shrinks as density grows (34× slower
   at 0.5% density, 1.8× slower at 100%) but never reverses.
2. **Bellman–Ford beats Dijkstra (array) on sparse graphs.** At V = 1000 the crossover lies between 5% density
   (Bellman–Ford 21 ms, array 26 ms) and 10% density (33 ms vs 28 ms). Below it, Bellman–Ford's early stop
   makes it finish in a handful of rounds; above it, its rounds × E cost overtakes the array's V² scan.
3. **Bellman–Ford's speed depends on edge order.** On random edge order it stopped after 4–11 rounds at every
   size. On the adverse order it needed all V − 1 rounds: at V = 2000 that is 859 ms instead of 4.8 ms, about
   180× slower, with the same number of edges.
4. **Detecting a negative cycle costs Bellman–Ford its full worst case**: all V rounds ran on every
   negative-cycle graph (1,164 ms at V = 2000).
5. **Dijkstra gave wrong answers on all 10 negative-weight configurations** (5 negative-edge graphs, 5
   negative-cycle graphs), and never detected a cycle. Bellman–Ford was correct on all of them.

**Recommendation.** Use Dijkstra with a binary heap whenever all weights are non-negative. Use Bellman–Ford
whenever negative weights may be present, accepting its O(V·E) worst case. Dijkstra with an array was never the
best choice in our Python experiments.

## Setup

| Item | Value |
| --- | --- |
| Machine | Intel64 Family 6 Model 186 (12 logical CPUs), Windows 11, on mains power, "Best performance" mode |
| Python | CPython 3.13.2 |
| Timing | `time.perf_counter`, median of 10 runs after 2 warm-ups, garbage collector paused during timed runs |
| Memory | `tracemalloc` peak during the algorithm, in one separate untimed run |
| Timed | the algorithm call only (not generation, file loading or plotting) |
| Time limit | 60 s per single run (never reached) |
| Seeds | fixed per configuration (CRC32 of family, size and density), stored with every result |
| Total run time | 160 s |
| Noise | typical spread between fastest and slowest of the 10 runs: 13%; 3 of 108 rows above 2× (all heap runs under 3 ms) |

Input families (see `backend/benchmarks/generators.py`):

| Family | Sizes (V) | Edges | Weights |
| --- | --- | --- | --- |
| Sparse | 100 – 5,000 | 4 per vertex, every vertex reachable | 1–100 |
| Dense | 100 – 2,000 | 50% of all pairs | 1–100 |
| Density sweep | 1,000 | 0.5% – 100% of all pairs | 1–100 |
| Negative edges | 100 – 2,000 | sparse, reweighted with potentials (no negative cycle) | about −100 to 200 |
| Negative cycle | 100 – 2,000 | sparse + one planted 3-vertex cycle of total −3 | |
| Adverse ordering | 100 – 2,000 | weight-1 path listed in reverse + heavy extra edges | |

Dense graphs stop at V = 2,000 (2 million edges). At V = 5,000 a dense graph would have about 12.5 million
edges and need about 2.3 GB of memory just to build in Python.

## Results

### Sparse graphs (4 edges per vertex)

| V | E | Heap (ms) | Array (ms) | Bellman–Ford (ms) | BF rounds |
| --- | --- | --- | --- | --- | --- |
| 100 | 400 | 0.07 | 0.28 | 0.11 | 5 |
| 500 | 2,000 | 0.39 | 6.48 | 0.86 | 7 |
| 1,000 | 4,000 | 0.76 | 26.96 | 1.70 | 7 |
| 2,000 | 8,000 | 1.51 | 110.81 | 4.75 | 10 |
| 5,000 | 20,000 | 5.22 | 698.64 | 13.13 | 11 |

![Running time, sparse graphs](../backend/benchmarks/results/plots/time_sparse.png)

**Growth matches the theory.** From V = 100 to 5,000 (50× more vertices):

- the array version got **2,500× slower** (50² = 2,500: its O(V²) scan dominates);
- the heap version got **75× slower** (V log V predicts 50 × log 5000 / log 100 ≈ 92: O((V + E) log V)
  with E = 4V; the measured growth is slightly below it because small runs carry fixed overheads);
- Bellman–Ford got about 120× slower: E grew 50× and the rounds needed grew from 5 to 11.

### Dense graphs (50% of pairs)

| V | E | Heap (ms) | Array (ms) | Bellman–Ford (ms) |
| --- | --- | --- | --- | --- |
| 100 | 4,932 | 0.25 | 0.39 | 1.26 |
| 500 | 124,112 | 4.31 | 9.11 | 27.79 |
| 1,000 | 499,539 | 15.24 | 36.60 | 92.60 |
| 2,000 | 1,999,591 | 59.27 | 151.73 | 372.90 |

![Running time, dense graphs](../backend/benchmarks/results/plots/time_dense.png)

### Density sweep (V = 1,000)

| Density | E | Heap (ms) | Array (ms) | Bellman–Ford (ms) |
| --- | --- | --- | --- | --- |
| 0.5% | 5,057 | 0.79 | 27.02 | 2.07 |
| 2% | 19,901 | 1.62 | 25.46 | 6.64 |
| 5% | 50,009 | 3.04 | 26.30 | 21.18 |
| 10% | 100,437 | 4.71 | 28.11 | 33.23 |
| 25% | 249,908 | 8.62 | 30.88 | 59.05 |
| 50% | 499,148 | 15.29 | 38.01 | 115.97 |
| 100% | 999,000 | 28.69 | 50.71 | 184.40 |

![Running time vs density](../backend/benchmarks/results/plots/time_density_sweep.png)

The array version's time is nearly flat (26 → 51 ms) because its V² = 1,000,000-cell scan costs the same at
every density; only the relaxations grow. The heap and Bellman–Ford grow with E.

### Why the heap still wins on dense graphs

The heap version's extra cost over the array version is the heap operations, about one push per *successful*
relaxation. With random weights, few relaxations succeed: on the complete graph (999,000 edges) the heap did
only **4,612 pushes**. So the heap version did about 1 million relaxations plus 4,612 cheap heap operations,
while the array version did the same 1 million relaxations **plus** a 1-million-cell scan. In Python each scanned
cell is an interpreted loop iteration, so the scan is the larger cost.

The array version would win only on inputs where almost every relaxation succeeds (forcing about E pushes of
O(log V) each). Such adversarial weights are possible, but were not part of this experiment plan.

### Bellman–Ford: edge order and negative cycles

| V | Random order: rounds / ms | Adverse order: rounds / ms | Negative cycle: rounds / ms |
| --- | --- | --- | --- |
| 100 | 5 / 0.11 | 100 / 2.09 | 100 / 2.32 |
| 500 | 7 / 0.86 | 500 / 60.58 | 500 / 76.16 |
| 1,000 | 7 / 1.70 | 1,000 / 225.04 | 1,000 / 291.03 |
| 2,000 | 10 / 4.75 | 2,000 / 858.66 | 2,000 / 1,163.94 |

(Rounds include the detection round when it ran.)

![Bellman–Ford rounds](../backend/benchmarks/results/plots/bellman_ford_rounds.png)

### Negative weights

| Family | Dijkstra (heap) | Dijkstra (array) | Bellman–Ford |
| --- | --- | --- | --- |
| Negative edges, no cycle (5 sizes) | wrong on 5 / 5 | wrong on 5 / 5 | correct on 5 / 5 |
| Negative cycle (5 sizes) | cycle missed on 5 / 5 | cycle missed on 5 / 5 | cycle detected on 5 / 5 |

Dijkstra still runs fast on these inputs, which is the danger: its answer looks normal but is wrong. The
program therefore warns whenever Dijkstra is used on a graph with negative weights.

### Memory (peak during the algorithm)

| Graph | Heap (KB) | Array (KB) | Bellman–Ford (KB) |
| --- | --- | --- | --- |
| Sparse, V = 5,000 | 303 | 196 | 134 |
| Dense, V = 2,000 | 600 | 58 | 32 |

All three use extra memory that grows with V, not E, as their analysis predicts (O(V + pushes) for the heap,
O(V) for the other two). The heap version also stores outdated entries left by lazy deletion.

An earlier version of Bellman–Ford copied the edge list before its rounds, using 141,734 KB on the dense
V = 2,000 graph, which contradicted its O(V) space analysis. It now reads the edge list in place; that was also
faster (373 ms instead of 507 ms).

## Other figures

- `operations_sparse.png`, `operations_dense.png`: total basic operations vs size
- `memory_sparse.png`: peak memory vs size
- `time_adverse.png`: running time on the adverse ordering

## Limits of this experiment

- Pure Python: interpreted loop iterations cost far more than in a compiled language, which penalises the
  array version's scan. In C or Java the dense-graph result could differ.
- Random uniform weights: they make successful relaxations rare and so favour the heap.
- Each configuration uses one graph (one seed); the 10 repetitions measure timing noise, not variation between
  graphs.
- One machine.
