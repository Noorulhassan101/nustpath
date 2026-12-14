// Thin wrapper over the Flask API. All algorithm work happens in Python; this file only fetches results.

async function post(path, body) {
  return parse(await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }))
}

async function parse(res) {
  let body
  try {
    body = await res.json()
  } catch {
    throw new Error(`The server sent an unreadable reply (${res.status}).`)
  }
  if (!res.ok) throw new Error(body.error || `Request failed (${res.status}).`)
  return body
}

async function get(path, params = {}) {
  const query = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== ''),
  )
  const url = query.toString() ? `${path}?${query}` : path
  return parse(await fetch(url))
}

export const api = {
  campus: () => get('/api/campus'),
  route: (from, to, algorithm) => get('/api/route', { from, to, algorithm }),
  destinations: (source, algorithm) => get('/api/destinations', { source, algorithm }),
  compare: (source, to) => get('/api/compare', { source, to }),
  negative: () => get('/api/negative'),
  negativeRoute: (from, to) => get('/api/negative/route', { from, to }),
  negativeCycle: (source) => get('/api/negative/cycle', { source }),
  animation: (algorithm, source) => get('/api/animation', { algorithm, source }),
  benchmarks: () => get('/api/benchmarks'),
  graphLoad: (text) => post('/api/graph/load', { text }),
  graphGenerate: (g) => get('/api/graph/generate', g),
  graphRun: (text, algorithm, source) => post('/api/graph/run', { text, algorithm, source }),
  graphAnimation: (text, algorithm, source) => post('/api/graph/animation', { text, algorithm, source }),
}

export const ALGORITHM_LABELS = {
  'dijkstra-heap': 'Dijkstra (binary heap)',
  'dijkstra-array': 'Dijkstra (array)',
  'bellman-ford': 'Bellman–Ford',
}

export const CATEGORY_COLORS = {
  school: '#1f77b4',
  hostel: '#9467bd',
  food: '#ff7f0e',
  gate: '#2ca02c',
  sports: '#17becf',
  office: '#8c564b',
  facility: '#e377c2',
  landmark: '#7f7f7f',
}

// Green (near) -> yellow -> red (far), for walking times.
export function timeColor(minutes, max) {
  if (minutes === null || minutes === undefined) return '#999999'
  const t = Math.max(0, Math.min(1, max > 0 ? minutes / max : 0))
  const hue = 120 * (1 - t)
  return `hsl(${hue}, 75%, 42%)`
}

export const fmtMinutes = (m) => (m === null || m === undefined ? '—' : `${m.toFixed(1)} min`)
