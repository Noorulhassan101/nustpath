import { useEffect, useState } from 'react'
import { ALGORITHM_LABELS, api } from './api'
import { describe } from './animation'
import { AlgorithmSelect } from './RoutePanel'

// F5: step-by-step animation of an algorithm on the 61-place small graph.
export default function AnimatePanel({ campus, state, setState }) {
  const { anim, step, playing, speed, algorithm, source } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const total = anim ? anim.steps.length : 0

  // Advance one step at a time while playing.
  useEffect(() => {
    if (!playing || !anim) return undefined
    const timer = setInterval(() => {
      setState((s) => {
        if (s.step >= s.anim.steps.length) return { ...s, playing: false }
        return { ...s, step: s.step + 1 }
      })
    }, 1000 / speed)
    return () => clearInterval(timer)
  }, [playing, speed, anim, setState])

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
          <div className="player">
            <button type="button" title="Back to start" onClick={() => set({ step: 0, playing: false })}>
              ⏮
            </button>
            <button type="button" title="Step back" onClick={() => set({ step: Math.max(0, step - 1), playing: false })}>
              ◀
            </button>
            <button
              type="button"
              className="play"
              onClick={() => set({ playing: !playing, step: step >= total ? 0 : step })}
            >
              {playing ? '⏸ Pause' : '▶ Play'}
            </button>
            <button type="button" title="Step forward" onClick={() => set({ step: Math.min(total, step + 1), playing: false })}>
              ▶
            </button>
            <button type="button" title="Jump to end" onClick={() => set({ step: total, playing: false })}>
              ⏭
            </button>
          </div>
          <input
            type="range"
            className="scrub"
            min={0}
            max={total}
            value={step}
            onChange={(e) => set({ step: Number(e.target.value), playing: false })}
          />
          <p className="muted small">
            Step {step} of {total}
          </p>
          <label className="field">
            <span>Speed: {speed} steps per second</span>
            <input type="range" min={0.5} max={4} step={0.5} value={speed} onChange={(e) => set({ speed: Number(e.target.value) })} />
          </label>
          <p className="explain">{describe(anim, step)}</p>
          <div className="legend-list small">
            {anim.steps[0]?.settled !== undefined ? (
              <>
                <span><i style={{ background: '#dc2626' }} /> settled this step</span>
                <span><i style={{ background: '#1e3a8a' }} /> settled (final)</span>
                <span><i style={{ background: '#facc15' }} /> reached, not settled</span>
              </>
            ) : (
              <span><i style={{ background: '#facc15' }} /> reached so far</span>
            )}
            <span><i style={{ background: '#d1d5db' }} /> not reached (∞)</span>
            <span><i className="bar" style={{ background: '#f97316' }} /> improved this step</span>
            <span><i className="bar" style={{ background: '#2563eb' }} /> shortest-path tree</span>
          </div>
          <p className="muted small">
            Totals: {Object.entries(anim.counts).map(([k, v]) => `${k.replace('_', ' ')} ${v.toLocaleString()}`).join(', ')}
          </p>
        </div>
      )}
    </section>
  )
}
