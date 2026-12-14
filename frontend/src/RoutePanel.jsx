import { useState } from 'react'
import { ALGORITHM_LABELS, api, fmtMinutes } from './api'
import PlacePicker from './PlacePicker'

// F1: route finder.
export default function RoutePanel({ campus, from, to, setFrom, setTo, result, setResult }) {
  const [algorithm, setAlgorithm] = useState('dijkstra-heap')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function findRoute() {
    if (from === null || to === null) {
      setError('Choose both a start and a destination.')
      return
    }
    setBusy(true)
    setError(null)
    try {
      setResult(await api.route(from, to, algorithm))
    } catch (e) {
      setError(e.message)
      setResult(null)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section>
      <p className="hint">Pick two places from the lists, or click the start and then the destination on the map.</p>
      <PlacePicker label="From" places={campus.places} value={from} onChange={(id) => setFrom(id)} />
      <PlacePicker label="To" places={campus.places} value={to} onChange={(id) => setTo(id)} />
      <AlgorithmSelect value={algorithm} onChange={setAlgorithm} algorithms={campus.algorithms} />
      <button type="button" onClick={findRoute} disabled={busy}>
        {busy ? 'Finding…' : 'Find route'}
      </button>
      {error && <p className="error">{error}</p>}
      {result && (
        <div className="result">
          <h3>
            {result.from} → {result.to}
          </h3>
          <div className="stats">
            <div>
              <strong>{fmtMinutes(result.minutes)}</strong>
              <span>walking</span>
            </div>
            <div>
              <strong>{result.metres.toLocaleString()} m</strong>
              <span>distance</span>
            </div>
          </div>
          <p>
            <span className="muted">Places passed:</span>{' '}
            {result.places_passed.length ? result.places_passed.join(' → ') : 'none on the way'}
          </p>
          <p className="muted small">
            {ALGORITHM_LABELS[result.algorithm]} · {result.time_ms.toFixed(2)} ms (single run) ·{' '}
            {Object.entries(result.counts)
              .map(([k, v]) => `${k.replace('_', ' ')} ${v.toLocaleString()}`)
              .join(', ')}
          </p>
        </div>
      )}
    </section>
  )
}

export function AlgorithmSelect({ value, onChange, algorithms }) {
  return (
    <label className="field">
      <span>Algorithm</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {algorithms.map((a) => (
          <option key={a} value={a}>
            {ALGORITHM_LABELS[a] ?? a}
          </option>
        ))}
      </select>
    </label>
  )
}
