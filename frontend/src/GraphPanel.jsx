import { useState } from 'react'
import { ALGORITHM_LABELS, api } from './api'
import Player from './Player'
import { AlgorithmSelect } from './RoutePanel'

const FAMILIES = {
  sparse: 'Sparse (4 edges per vertex)',
  dense: 'Dense (choose a density)',
  negative_edges: 'Negative edges, no negative cycle',
  negative_cycle: 'With a negative cycle',
  adverse: 'Adverse order (Bellman–Ford worst case)',
}

const fmt = (d) => (d === null || d === undefined ? '∞' : `${Math.round(d * 100) / 100}`)

// F6: run the algorithms on an uploaded or generated graph.
export default function GraphPanel({ campus, state, setState }) {
  const { info, text, algorithm, source, result, anim, showAnimation } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [gen, setGen] = useState({ family: 'sparse', vertices: 20, density: 0.3, seed: 1 })
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function guard(fn) {
    setBusy(true)
    setError(null)
    try {
      await fn()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  const reset = { result: null, anim: null, showAnimation: false, step: 0, playing: false, source: 0 }

  function onUpload(e) {
    const file = e.target.files?.[0]
    if (!file) return
    guard(async () => {
      const content = await file.text()
      const d = await api.graphLoad(content)
      set({ ...reset, info: d, text: content, name: file.name })
    })
    e.target.value = ''
  }

  const generate = () =>
    guard(async () => {
      const d = await api.graphGenerate(gen)
      set({ ...reset, info: d, text: d.text, name: `${gen.family}-${gen.vertices}-seed${gen.seed}.txt` })
    })

  const run = () => guard(async () => set({ result: await api.graphRun(text, algorithm, source), showAnimation: false }))

  const animate = () =>
    guard(async () => {
      const data = await api.graphAnimation(text, algorithm, source)
      // The player and its step sentences need a name per vertex (campus animations name places).
      const places = Array.from({ length: info.vertices }, (_, v) => ({ name: `vertex ${v}` }))
      set({ anim: { ...data, places }, showAnimation: true, step: 0, playing: false })
    })

  function download() {
    const url = URL.createObjectURL(new Blob([text], { type: 'text/plain' }))
    const a = document.createElement('a')
    a.href = url
    a.download = state.name || 'graph.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <section>
      <p className="hint">
        Run the algorithms on any graph in the standard format (first line: vertices edges; then one edge per line:
        from to weight).
      </p>
      <label className="field">
        <span>Upload a graph file</span>
        <input type="file" accept=".txt,text/plain" onChange={onUpload} disabled={busy} />
      </label>
      <details className="generator">
        <summary>…or generate a random graph</summary>
        <label className="field">
          <span>Family</span>
          <select value={gen.family} onChange={(e) => setGen({ ...gen, family: e.target.value })}>
            {Object.entries(FAMILIES).map(([k, label]) => (
              <option key={k} value={k}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <div className="row">
          <label className="field">
            <span>Vertices</span>
            <input type="number" min={3} max={2000} value={gen.vertices} onChange={(e) => setGen({ ...gen, vertices: e.target.value })} />
          </label>
          {gen.family === 'dense' && (
            <label className="field">
              <span>Density</span>
              <input type="number" min={0.01} max={1} step={0.05} value={gen.density} onChange={(e) => setGen({ ...gen, density: e.target.value })} />
            </label>
          )}
          <label className="field">
            <span>Seed</span>
            <input type="number" value={gen.seed} onChange={(e) => setGen({ ...gen, seed: e.target.value })} />
          </label>
        </div>
        <button type="button" className="secondary" onClick={generate} disabled={busy}>
          Generate
        </button>
      </details>
      {error && <p className="error">{error}</p>}

      {info && (
        <div className="result">
          <h3>
            {state.name}: {info.vertices.toLocaleString()} vertices, {info.edges.toLocaleString()} edges
          </h3>
          {info.has_negative && <p className="muted">Contains negative weights.</p>}
          <button type="button" className="link" onClick={download}>
            Download as a file
          </button>
          <AlgorithmSelect value={algorithm} onChange={(a) => set({ algorithm: a, result: null, anim: null, showAnimation: false })} algorithms={campus.algorithms} />
          <label className="field">
            <span>Start vertex (0 to {info.vertices - 1})</span>
            <input
              type="number"
              min={0}
              max={info.vertices - 1}
              value={source}
              onChange={(e) => set({ source: e.target.value === '' ? '' : Number(e.target.value), result: null, anim: null, showAnimation: false })}
            />
          </label>
          <div className="row">
            <button type="button" onClick={run} disabled={busy}>
              Run
            </button>
            <button type="button" className="secondary" onClick={animate} disabled={busy || !info.can_animate || !info.drawn}>
              Animate
            </button>
          </div>
          {!info.can_animate && <p className="muted small">Too large to animate (animations are limited to {info.limits.animate} vertices).</p>}
        </div>
      )}

      {showAnimation && anim && <Player state={state} setState={setState} />}

      {result && !showAnimation && (
        <div className="result">
          {result.warning && <div className="banner">⚠ {result.warning}</div>}
          {result.negative_cycle ? (
            <>
              <div className="banner">⚠ Negative cycle detected</div>
              <p>
                Cycle: <strong>{[...result.negative_cycle, result.negative_cycle[0]].join(' → ')}</strong> (red in the
                drawing). Shortest paths are not defined.
              </p>
            </>
          ) : (
            <>
              <p>
                Reachable: {result.reachable} of {info.vertices}. Farthest: vertex {result.farthest.vertex} (
                {fmt(result.farthest.distance)}).
              </p>
              <div className="table-scroll">
                <table className="compare">
                  <thead>
                    <tr>
                      <th>Vertex</th>
                      <th>Distance</th>
                      <th>Route</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.rows.map((row) => (
                      <tr key={row.vertex}>
                        <td>{row.vertex}</td>
                        <td>{fmt(row.distance)}</td>
                        <td className="route-cell">
                          {row.path === 'loop' ? 'predecessors loop' : row.path ? row.path.join(' → ') : '—'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {result.rows_truncated && <p className="muted small">Showing the first {result.rows.length} vertices.</p>}
            </>
          )}
          <p className="muted small">
            {ALGORITHM_LABELS[result.algorithm]} · {result.time_ms.toFixed(2)} ms (single run) ·{' '}
            {Object.entries(result.counts).map(([k, v]) => `${k.replace('_', ' ')} ${v.toLocaleString()}`).join(', ')}
          </p>
        </div>
      )}
    </section>
  )
}
