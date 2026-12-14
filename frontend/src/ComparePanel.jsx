import { useState } from 'react'
import { ALGORITHM_LABELS, api, fmtMinutes } from './api'
import PlacePicker from './PlacePicker'

const COUNT_LABELS = {
  relaxations: 'Relaxations',
  scans: 'Array scans',
  heap_pushes: 'Heap pushes',
  heap_pops: 'Heap pops',
  rounds: 'Rounds',
}

// F3: run all three algorithms from the same place on the same graph.
export default function ComparePanel({ campus, source, setSource, target, setTarget, result, setResult }) {
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function runAll() {
    if (source === null) {
      setError('Choose a starting place.')
      return
    }
    setBusy(true)
    setError(null)
    try {
      setResult(await api.compare(source, target))
    } catch (e) {
      setError(e.message)
      setResult(null)
    } finally {
      setBusy(false)
    }
  }

  const keys = result ? Object.keys(COUNT_LABELS).filter((k) => result.results.some((r) => k in r.counts)) : []

  return (
    <section>
      <p className="hint">
        Runs all three algorithms on the full campus graph ({campus.graph.vertices.toLocaleString()} vertices,{' '}
        {campus.graph.edges.toLocaleString()} edges) from the same place.
      </p>
      <PlacePicker label="From" places={campus.places} value={source} onChange={(id) => setSource(id)} />
      <PlacePicker label="To (optional)" places={campus.places} value={target} onChange={(id) => setTarget(id)} />
      <button type="button" onClick={runAll} disabled={busy}>
        {busy ? 'Running…' : 'Run all three'}
      </button>
      {error && <p className="error">{error}</p>}
      {result && (
        <div className="result">
          <p className={result.distances_match ? 'ok' : 'error'}>
            {result.distances_match
              ? '✓ All three found the same distance to every vertex.'
              : '✗ The algorithms disagree on some distances.'}
          </p>
          <table className="compare">
            <thead>
              <tr>
                <th />
                {result.results.map((r) => (
                  <th key={r.algorithm}>{ALGORITHM_LABELS[r.algorithm]}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {result.target && (
                <tr>
                  <td>To {result.target}</td>
                  {result.results.map((r) => (
                    <td key={r.algorithm}>{fmtMinutes(r.minutes_to_target)}</td>
                  ))}
                </tr>
              )}
              <tr>
                <td>Time</td>
                {result.results.map((r) => (
                  <td key={r.algorithm}>{r.time_ms.toFixed(2)} ms</td>
                ))}
              </tr>
              {keys.map((k) => (
                <tr key={k}>
                  <td>{COUNT_LABELS[k]}</td>
                  {result.results.map((r) => (
                    <td key={r.algorithm}>{k in r.counts ? r.counts[k].toLocaleString() : '—'}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <p className="muted small">Times are a {result.note}; see the benchmark results for fair timings.</p>
        </div>
      )}
    </section>
  )
}
