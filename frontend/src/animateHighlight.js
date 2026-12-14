// What the map draws on the Animate tab: the small graph coloured by the algorithm's state at the current step.
import { stateAt } from './animation'

export function animateHighlight(state, setState) {
  const { anim, step } = state
  if (!anim) return {}
  const { dist, pred, settled, current } = stateAt(anim, step)
  const pos = (v) => [anim.places[v].lat, anim.places[v].lon]
  const isDijkstra = anim.steps[0]?.settled !== undefined

  const lines = [
    {
      key: 'edges',
      positions: anim.edges.map(([u, v]) => [pos(u), pos(v)]),
      style: { color: '#6b7280', weight: 2, opacity: 0.6 },
    },
  ]
  const tree = []
  pred.forEach((p, v) => {
    if (p !== null) tree.push([pos(p), pos(v)])
  })
  if (tree.length) lines.push({ key: 'tree', positions: tree, style: { color: '#2563eb', weight: 4, opacity: 0.9 } })
  if (current?.changes.length) {
    lines.push({
      key: `improved-${step}`,
      positions: current.changes.map(([v, , p]) => [pos(p), pos(v)]),
      style: { color: '#f97316', weight: 7, opacity: 0.95 },
    })
  }

  const nodes = anim.places.map((p, v) => {
    const reached = dist[v] !== null
    let fill = '#d1d5db'
    if (reached) fill = '#facc15'
    if (isDijkstra && settled.has(v)) fill = '#1e3a8a'
    const isCurrent = isDijkstra && current?.settled === v
    if (isCurrent) fill = '#dc2626'
    const isSource = v === anim.source
    return {
      key: `n-${v}`,
      lat: p.lat,
      lon: p.lon,
      radius: isCurrent || isSource ? 10 : 7,
      fill,
      stroke: isSource ? '#111' : '#ffffff',
      strokeWidth: isSource ? 3 : 1.5,
      label: `${p.name}: ${reached ? `${dist[v].toFixed(1)} min` : '∞'}`,
      permanentLabel: isCurrent,
      onClick: () => setState((s) => ({ ...s, source: v, anim: null })),
    }
  })
  return { lines, nodes }
}
