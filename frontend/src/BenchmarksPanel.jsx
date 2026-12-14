import { useEffect, useState } from 'react'
import { api } from './api'
import { CHARTS, FINDINGS } from './benchmarks'

// F7 sidebar: pick a chart, read the findings and how the numbers were measured.
export default function BenchmarksPanel({ state, setState }) {
  const { data, chartId, family } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [error, setError] = useState(null)

  useEffect(() => {
    if (data) return
    api
      .benchmarks()
      .then((d) => setState((s) => ({ ...s, data: d })))
      .catch((e) => setError(e.message))
  }, [data, setState])

  const chart = CHARTS.find((c) => c.id === chartId)
  const env = data?.environment

  return (
    <section>
      <p className="hint">
        Results of the benchmark run on a laptop (not this web server): every configuration timed 10 times, median shown.
      </p>
      <label className="field">
        <span>Chart</span>
        <select value={chartId} onChange={(e) => set({ chartId: e.target.value, family: null })}>
          {CHARTS.map((c) => (
            <option key={c.id} value={c.id}>
              {c.title}
            </option>
          ))}
        </select>
      </label>
      {chart.familySwitch && (
        <div className="switch">
          {chart.familySwitch.map((f) => (
            <button key={f} type="button" className={(family ?? chart.family) === f ? 'active' : ''} onClick={() => set({ family: f })}>
              {f}
            </button>
          ))}
        </div>
      )}
      <p className="explain">{chart.note}</p>
      {error && <p className="error">{error}</p>}
      <div className="result">
        <h3>Main findings</h3>
        <ol className="findings">
          {FINDINGS.map((f) => (
            <li key={f}>{f}</li>
          ))}
        </ol>
        <p>
          <strong>Use</strong> the heap version whenever all weights are non-negative, and Bellman–Ford whenever negative
          weights may appear.
        </p>
      </div>
      {env && (
        <div className="result small muted">
          <h3>How it was measured</h3>
          <p>
            {env.processor} ({env.cpu_count} logical CPUs), {env.os}, Python {env.python}. {env.repetitions} timed runs
            after {env.warmups} warm-ups per configuration; garbage collector paused; only the algorithm call timed. Memory
            from a separate tracemalloc run. Run on {env.date_utc.slice(0, 10)} in {Math.round(env.total_seconds)} s.
          </p>
        </div>
      )}
    </section>
  )
}
