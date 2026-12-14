import { useEffect } from 'react'
import { describe } from './animation'

// Play/pause, step and speed controls for a recorded trace. `state` holds { anim, step, playing, speed }.
export default function Player({ state, setState }) {
  const { anim, step, playing, speed } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const total = anim.steps.length

  // Advance one step at a time while playing.
  useEffect(() => {
    if (!playing) return undefined
    const timer = setInterval(() => {
      setState((s) => {
        if (!s.anim || s.step >= s.anim.steps.length) return { ...s, playing: false }
        return { ...s, step: s.step + 1 }
      })
    }, 1000 / speed)
    return () => clearInterval(timer)
  }, [playing, speed, setState])

  const isDijkstra = anim.steps[0]?.settled !== undefined

  return (
    <>
      <div className="player">
        <button type="button" title="Back to start" onClick={() => set({ step: 0, playing: false })}>
          ⏮
        </button>
        <button type="button" title="Step back" onClick={() => set({ step: Math.max(0, step - 1), playing: false })}>
          ◀
        </button>
        <button type="button" className="play" onClick={() => set({ playing: !playing, step: step >= total ? 0 : step })}>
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
        {isDijkstra ? (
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
    </>
  )
}
