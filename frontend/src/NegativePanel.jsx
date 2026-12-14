import { useEffect, useState } from 'react'
import { api, fmtMinutes } from './api'
import PlacePicker from './PlacePicker'

// F4: what goes wrong with negative weights. Dijkstra vs Bellman-Ford on the delivery map,
// and Bellman-Ford detecting the loop on the negative-cycle map.
export default function NegativePanel({ campus, state, setState }) {
  const { info, mode, from, to, routeResult, cycleResult } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (info) return
    api
      .negative()
      .then((d) => setState((s) => ({ ...s, info: d, from: d.default_from, to: d.default_to })))
      .catch((e) => setError(e.message))
  }, [info, setState])

  async function run() {
    setBusy(true)
    setError(null)
    try {
      if (mode === 'delivery') {
        if (from === null || to === null) throw new Error('Choose both a start and a destination.')
        set({ routeResult: await api.negativeRoute(from, to) })
      } else {
        set({ cycleResult: await api.negativeCycle(info.cycle_source) })
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  if (!info) return <p className="muted">{error ?? 'Loading…'}</p>

  return (
    <section>
      <div className="switch">
        <button type="button" className={mode === 'delivery' ? 'active' : ''} onClick={() => set({ mode: 'delivery' })}>
          Delivery map
        </button>
        <button type="button" className={mode === 'cycle' ? 'active' : ''} onClick={() => set({ mode: 'cycle' })}>
          Negative-cycle map
        </button>
      </div>

      {mode === 'delivery' ? (
        <>
          <p className="hint">
            A courier is paid for 5 deliveries (purple arrows), so those one-way legs have a <strong>negative</strong>{' '}
            cost. Dijkstra settles places too early and misses some of these shortcuts; Bellman–Ford does not.
          </p>
          <PlacePicker label="From" places={campus.places} value={from} onChange={(id) => set({ from: id })} />
          <PlacePicker label="To" places={campus.places} value={to} onChange={(id) => set({ to: id })} />
          <button type="button" onClick={run} disabled={busy}>
            {busy ? 'Running…' : 'Run Dijkstra and Bellman–Ford'}
          </button>
        </>
      ) : (
        <>
          <p className="hint">
            The same map plus one more paid leg back from SEECS to Concordia 2. Going C2 → SEECS → C2 now earns money
            every lap: a <strong>negative cycle</strong>, so shortest paths are not defined. Bellman–Ford detects it.
          </p>
          <button type="button" onClick={run} disabled={busy}>
            {busy ? 'Running…' : 'Run Bellman–Ford from Concordia 2'}
          </button>
        </>
      )}
      {error && <p className="error">{error}</p>}

      {mode === 'delivery' && routeResult && (
        <div className="result">
          <h3>
            {routeResult.from} → {routeResult.to}
          </h3>
          <div className="banner">⚠ {routeResult.warning}</div>
          <table className="compare">
            <thead>
              <tr>
                <th />
                <th>
                  <span className="swatch orange" /> Dijkstra (heap)
                </th>
                <th>
                  <span className="swatch green" /> Bellman–Ford
                </th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Cost</td>
                <td className={routeResult.dijkstra_wrong ? 'error' : ''}>{fmtMinutes(routeResult.dijkstra.minutes)}</td>
                <td className="ok">{fmtMinutes(routeResult.bellman_ford.minutes)}</td>
              </tr>
              <tr>
                <td>Time</td>
                <td>{routeResult.dijkstra.time_ms.toFixed(2)} ms</td>
                <td>{routeResult.bellman_ford.time_ms.toFixed(2)} ms</td>
              </tr>
            </tbody>
          </table>
          <p className={routeResult.dijkstra_wrong ? 'error' : 'ok'}>
            {routeResult.dijkstra_wrong
              ? `Dijkstra is wrong by ${routeResult.difference_minutes.toFixed(2)} min: it missed a cheaper route through a paid delivery leg.`
              : 'Here Dijkstra happens to be right, but nothing guarantees it on this map.'}
          </p>
          {routeResult.dijkstra.path === null && (
            <p className="muted small">Dijkstra's predecessors loop, so it cannot even draw its route.</p>
          )}
        </div>
      )}

      {mode === 'cycle' && cycleResult && (
        <div className="result">
          {cycleResult.has_negative_cycle ? (
            <>
              <div className="banner">⚠ Negative cycle detected</div>
              <p>
                Loop: <strong>{[...new Set(cycleResult.cycle_places)].join(' → ')}</strong> and back, total cost{' '}
                <strong>{cycleResult.cycle_cost.toFixed(2)} min</strong> per lap (highlighted in red).
              </p>
              <p className="muted">
                Shortest paths are not defined: you could lap the loop forever and the cost keeps falling. Bellman–Ford
                reports this instead of distances. Dijkstra cannot detect it.
              </p>
              <p className="muted small">
                Bellman–Ford: {cycleResult.counts.rounds} rounds, {cycleResult.counts.relaxations.toLocaleString()}{' '}
                relaxations, {cycleResult.time_ms.toFixed(1)} ms.
              </p>
            </>
          ) : (
            <p className="ok">No negative cycle reachable from {cycleResult.source}.</p>
          )}
        </div>
      )}
    </section>
  )
}
