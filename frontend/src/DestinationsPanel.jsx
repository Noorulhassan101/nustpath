import { useState } from 'react'
import { ALGORITHM_LABELS, api, fmtMinutes, timeColor } from './api'
import PlacePicker from './PlacePicker'
import { AlgorithmSelect } from './RoutePanel'

// F2: walking time from one place to every other place, and the shortest-path tree.
export default function DestinationsPanel({ campus, source, setSource, result, setResult }) {
  const [algorithm, setAlgorithm] = useState('dijkstra-heap')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function show() {
    if (source === null) {
      setError('Choose a starting place.')
      return
    }
    setBusy(true)
    setError(null)
    try {
      setResult(await api.destinations(source, algorithm))
    } catch (e) {
      setError(e.message)
      setResult(null)
    } finally {
      setBusy(false)
    }
  }

  const max = result ? Math.max(...result.times.map((t) => t.minutes ?? 0)) : 0

  return (
    <section>
      <p className="hint">
        Colours every place by walking time from the starting place (green near, red far) and draws the shortest-path
        tree in blue.
      </p>
      <PlacePicker label="From" places={campus.places} value={source} onChange={(id) => setSource(id)} />
      <AlgorithmSelect value={algorithm} onChange={setAlgorithm} algorithms={campus.algorithms} />
      <button type="button" onClick={show} disabled={busy}>
        {busy ? 'Working…' : 'Show all destinations'}
      </button>
      {error && <p className="error">{error}</p>}
      {result && (
        <div className="result">
          <h3>From {result.source}</h3>
          <div className="legend">
            <span style={{ background: timeColor(0, max) }} /> 0 min
            <span style={{ background: timeColor(max / 2, max) }} /> {Math.round(max / 2)} min
            <span style={{ background: timeColor(max, max) }} /> {Math.round(max)} min
          </div>
          <p className="muted">Farthest places:</p>
          <ol className="farthest">
            {result.times
              .slice(-5)
              .reverse()
              .map((t) => (
                <li key={t.id}>
                  {t.name} <span className="muted">{fmtMinutes(t.minutes)}</span>
                </li>
              ))}
          </ol>
          <p className="muted small">
            {ALGORITHM_LABELS[result.algorithm]} · {result.time_ms.toFixed(2)} ms (single run)
          </p>
        </div>
      )}
    </section>
  )
}
