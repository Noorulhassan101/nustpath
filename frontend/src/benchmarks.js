// Shapes the saved benchmark rows (from results.json, via /api/benchmarks) into chart series.

export const SERIES = [
  { key: 'dijkstra-heap', label: 'Dijkstra (binary heap)', color: '#1f77b4' },
  { key: 'dijkstra-array', label: 'Dijkstra (array)', color: '#ff7f0e' },
  { key: 'bellman-ford', label: 'Bellman–Ford', color: '#2ca02c' },
]

const work = (r) => ['relaxations', 'scans', 'heap_pushes', 'heap_pops'].reduce((sum, k) => sum + (r[k] ?? 0), 0)

export const CHARTS = [
  {
    id: 'time_sparse',
    title: 'Running time, sparse graphs (4 edges per vertex)',
    family: 'sparse',
    x: 'vertices',
    xLabel: 'vertices (V)',
    y: (r) => r.median_ms,
    yLabel: 'median time (ms)',
    note: 'The array version grows like V² (2,500× slower for 50× more vertices); the heap version stays fastest.',
  },
  {
    id: 'time_dense',
    title: 'Running time, dense graphs (50% of all pairs)',
    family: 'dense',
    x: 'vertices',
    xLabel: 'vertices (V)',
    y: (r) => r.median_ms,
    yLabel: 'median time (ms)',
    note: 'Even on dense graphs the heap version wins with random weights: few relaxations improve a distance, so the heap stays small.',
  },
  {
    id: 'density',
    title: 'Running time vs density (V = 1,000)',
    family: 'density_sweep',
    x: (r) => r.density * 100,
    xLabel: 'density (% of all pairs)',
    y: (r) => r.median_ms,
    yLabel: 'median time (ms)',
    note: 'The array version is almost flat (its V² scan costs the same at every density). Bellman–Ford beats it below about 5–10% density.',
  },
  {
    id: 'work',
    title: 'Basic operations',
    family: 'sparse',
    familySwitch: ['sparse', 'dense'],
    x: 'vertices',
    xLabel: 'vertices (V)',
    y: work,
    yLabel: 'relaxations + scans + heap operations',
    note: 'Machine-independent work: the counts behind the times.',
  },
  {
    id: 'memory',
    title: 'Peak memory during the algorithm, sparse graphs',
    family: 'sparse',
    x: 'vertices',
    xLabel: 'vertices (V)',
    y: (r) => r.peak_memory_kb,
    yLabel: 'peak memory (KB)',
    note: 'All three need extra memory that grows with V, not E.',
  },
  {
    id: 'bf_order',
    title: 'Bellman–Ford rounds: random vs adverse edge order',
    special: 'bf_order',
    x: 'vertices',
    xLabel: 'vertices (V)',
    yLabel: 'rounds (passes over all edges)',
    note: 'Same number of edges, different order: random order stops after 4–11 rounds; the adverse order needs all V − 1.',
  },
]

const xOf = (chart, r) => (typeof chart.x === 'function' ? chart.x(r) : r[chart.x])

// One row per x value, one column per series: [{ x, 'dijkstra-heap': 1.2, ... }]
export function chartData(rows, chart, family) {
  if (chart.special === 'bf_order') {
    const by = {}
    for (const r of rows) {
      if (r.algorithm !== 'bellman-ford' || !['sparse', 'adverse'].includes(r.family) || r.rounds == null) continue
      by[r.vertices] ??= { x: r.vertices }
      by[r.vertices][r.family === 'sparse' ? 'random' : 'adverse'] = r.rounds
    }
    return Object.values(by).sort((a, b) => a.x - b.x)
  }
  const by = {}
  for (const r of rows) {
    if (r.family !== family || r.status === 'over_limit') continue
    const y = chart.y(r)
    if (y == null || y <= 0) continue
    const x = xOf(chart, r)
    by[x] ??= { x }
    by[x][r.algorithm] = y
  }
  return Object.values(by).sort((a, b) => a.x - b.x)
}

export const BF_SERIES = [
  { key: 'random', label: 'random edge order', color: '#2ca02c' },
  { key: 'adverse', label: 'adverse edge order', color: '#d62728' },
]

export const FINDINGS = [
  'Dijkstra with a binary heap was the fastest on every input without negative weights, at every size and density.',
  'Bellman–Ford beats Dijkstra (array) on sparse graphs: at V = 1,000 the switch is between 5% and 10% density.',
  'Edge order matters hugely for Bellman–Ford: the adverse order is about 180× slower at V = 2,000 (2,000 rounds vs 10).',
  'Detecting a negative cycle costs Bellman–Ford its full worst case: all V rounds.',
  'Dijkstra gave wrong answers on all 10 graphs with negative weights; Bellman–Ford was right on all of them.',
]
