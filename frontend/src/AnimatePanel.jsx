import { useState } from 'react'
import { ALGORITHM_LABELS, api } from './api'
import Player from './Player'
import { AlgorithmSelect } from './RoutePanel'

// F5: step-by-step animation of an algorithm on the 61-place small graph.
export default function AnimatePanel({ campus, state, setState }) {
  const { anim, algorithm, source } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function load() {
    setBusy(true)
    setError(null)
    try {
      const data = await api.animation(algorithm, source)
      set({ anim: data, step: 0, playing: false, source: data.source, places: data.places })
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  const smallPlaces = state.places ?? null // kept after the first load so the Start list stays visible

  return (
    <section>
      <p className="hint">
        Watch an algorithm work on a simplified map of 61 places. Dijkstra settles one place per step; Bellman–Ford
        relaxes every edge once per round.
      </p>
      <AlgorithmSelect value={algorithm} onChange={(a) => set({ algorithm: a, anim: null })} algorithms={campus.algorithms} />
      {smallPlaces && (
        <label className="field">
          <span>Start</span>
          <select value={source ?? ''} onChange={(e) => set({ source: Number(e.target.value), anim: null })}>
            {smallPlaces.map((p) => (
              <option key={p.vertex} value={p.vertex}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
      )}
      {!anim && (
        <button type="button" onClick={load} disabled={busy}>
          {busy ? 'Loading…' : 'Load animation'}
        </button>
      )}
      {error && <p className="error">{error}</p>}

      {anim && (
        <div className="result">
          <h3>
            {ALGORITHM_LABELS[anim.algorithm]} from {anim.places[anim.source].name}
          </h3>
          <Player state={state} setState={setState} />
          <p className="muted small">
            Totals: {Object.entries(anim.counts).map(([k, v]) => `${k.replace('_', ' ')} ${v.toLocaleString()}`).join(', ')}
          </p>
        </div>
      )}
    </section>
  )
}
