import { stateAt } from './animation'

const SIZE = 1000
const PAD = 60

// Draws a non-campus graph as circles and arrows at the positions Python computed (spring layout).
// Highlights the shortest-path tree, a negative cycle, or the animation's current step.
export default function GraphView({ graph }) {
  const { info, result, anim, step, showAnimation } = graph
  if (!info) {
    return (
      <div className="graph-empty">
        <p>Upload a graph file or generate one in the sidebar. It is drawn here.</p>
      </div>
    )
  }
  if (!info.drawn) {
    return (
      <div className="graph-empty">
        <p>
          This graph has {info.vertices.toLocaleString()} vertices, more than the {info.limits.draw} that can be drawn
          readably. Results appear in the sidebar.
        </p>
      </div>
    )
  }

  const n = info.vertices
  const xy = info.layout.map(([x, y]) => [PAD + x * (SIZE - 2 * PAD), PAD + (1 - y) * (SIZE - 2 * PAD)])
  const r = n <= 30 ? 16 : n <= 80 ? 11 : n <= 150 ? 7 : 5
  const showIds = n <= 80
  const showWeights = info.edges <= 60

  // What to colour: an animation step, or the final result.
  let dist = null
  let pred = null
  let settled = new Set()
  let current = null
  let source = null
  if (showAnimation && anim) {
    const s = stateAt(anim, step)
    dist = s.dist
    pred = s.pred
    settled = s.settled
    current = s.current
    source = anim.source
  } else if (result && !result.negative_cycle) {
    dist = result.rows.map((row) => row.distance)
    pred = result.pred
    source = result.source
  }
  const isDijkstraAnim = showAnimation && anim?.steps[0]?.settled !== undefined
  const tree = new Set()
  pred?.forEach((p, v) => p !== null && p !== undefined && tree.add(`${p}-${v}`))
  const improved = new Set((current?.changes ?? []).map(([v, , p]) => `${p}-${v}`))
  const cycle = result?.negative_cycle && !showAnimation ? result.negative_cycle : null
  const cycleEdges = new Set(cycle ? cycle.map((v, i) => `${v}-${cycle[(i + 1) % cycle.length]}`) : [])

  function edgeStyle(u, v) {
    const key = `${u}-${v}`
    if (cycleEdges.has(key)) return { stroke: '#dc2626', width: 5, marker: 'red' }
    if (improved.has(key)) return { stroke: '#f97316', width: 5, marker: 'orange' }
    if (tree.has(key)) return { stroke: '#2563eb', width: 3.5, marker: 'blue' }
    return { stroke: '#9ca3af', width: 1.3, marker: 'grey' }
  }

  function nodeFill(v) {
    if (cycle?.includes(v)) return '#dc2626'
    if (!dist) return '#e5e7eb'
    if (isDijkstraAnim && current?.settled === v) return '#dc2626'
    if (isDijkstraAnim && settled.has(v)) return '#1e3a8a'
    if (dist[v] === null || dist[v] === undefined) return '#d1d5db'
    return isDijkstraAnim ? '#facc15' : '#93c5fd'
  }

  // Shorten each arrow so it ends at the target circle's edge.
  function segment(u, v) {
    const [x1, y1] = xy[u]
    const [x2, y2] = xy[v]
    const d = Math.hypot(x2 - x1, y2 - y1) || 1
    return [x1 + ((x2 - x1) * r) / d, y1 + ((y2 - y1) * r) / d, x2 - ((x2 - x1) * (r + 4)) / d, y2 - ((y2 - y1) * (r + 4)) / d]
  }

  const colors = { grey: '#9ca3af', blue: '#2563eb', orange: '#f97316', red: '#dc2626' }

  return (
    <svg className="graph-view" viewBox={`0 0 ${SIZE} ${SIZE}`} role="img" aria-label="Graph drawing">
      <defs>
        {Object.entries(colors).map(([name, c]) => (
          <marker key={name} id={`arrow-${name}`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">
            <path d="M0 0L10 5L0 10z" fill={c} />
          </marker>
        ))}
      </defs>
      {info.edge_list.map(([u, v, w], i) => {
        if (u === v) return null
        const s = edgeStyle(u, v)
        const [x1, y1, x2, y2] = segment(u, v)
        return (
          <g key={i}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={s.stroke} strokeWidth={s.width} markerEnd={`url(#arrow-${s.marker})`} />
            {showWeights && (
              <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 - 6} className="edge-weight" textAnchor="middle">
                {w}
              </text>
            )}
          </g>
        )
      })}
      {xy.map(([x, y], v) => (
        <g key={v}>
          <circle cx={x} cy={y} r={r} fill={nodeFill(v)} stroke={v === source ? '#111' : '#fff'} strokeWidth={v === source ? 4 : 1.5}>
            <title>
              {`vertex ${v}${dist ? `: ${dist[v] === null || dist[v] === undefined ? '∞' : dist[v]}` : ''}`}
            </title>
          </circle>
          {showIds && (
            <text x={x} y={y + 5} className="node-id" textAnchor="middle">
              {v}
            </text>
          )}
          {dist && n <= 40 && (
            <text x={x} y={y - r - 6} className="node-dist" textAnchor="middle">
              {dist[v] === null || dist[v] === undefined ? '∞' : Math.round(dist[v] * 100) / 100}
            </text>
          )}
        </g>
      ))}
    </svg>
  )
}
