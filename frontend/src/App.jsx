import { useEffect, useMemo, useState } from 'react'
import { api, timeColor } from './api'
import CampusMap from './CampusMap'
import ErrorBoundary from './ErrorBoundary'
import AnimatePanel from './AnimatePanel'
import { animateHighlight } from './animateHighlight'
import BenchmarksPanel from './BenchmarksPanel'
import BenchmarksView from './BenchmarksView'
import ComparePanel from './ComparePanel'
import GraphPanel from './GraphPanel'
import GraphView from './GraphView'
import NegativePanel from './NegativePanel'
import { negativeHighlight } from './negativeHighlight'
import DestinationsPanel from './DestinationsPanel'
import RoutePanel from './RoutePanel'
import TheoryPanel from './TheoryPanel'
import TheoryView from './TheoryView'

const TABS = [
  { id: 'route', label: 'Route' },
  { id: 'destinations', label: 'From one place' },
  { id: 'compare', label: 'Compare' },
  { id: 'negative', label: 'Negative weights' },
  { id: 'animate', label: 'Animate' },
  { id: 'graph', label: 'Your graph' },
  { id: 'benchmarks', label: 'Benchmarks' },
  { id: 'theory', label: 'Theory' },
]

function App() {
  const [campus, setCampus] = useState(null)
  const [loadError, setLoadError] = useState(null)
  const [tab, setTab] = useState('route')

  const [from, setFrom] = useState(null)
  const [to, setTo] = useState(null)
  const [source, setSource] = useState(null)
  const [target, setTarget] = useState(null)
  const [routeResult, setRouteResult] = useState(null)
  const [destResult, setDestResult] = useState(null)
  const [compareResult, setCompareResult] = useState(null)
  const [animate, setAnimate] = useState({ anim: null, step: 0, playing: false, speed: 1.5, algorithm: 'dijkstra-heap', source: null, places: null })
  const [graph, setGraph] = useState({ info: null, text: '', name: '', algorithm: 'dijkstra-heap', source: 0, result: null, anim: null, showAnimation: false, step: 0, playing: false, speed: 1.5 })
  const [theory, setTheory] = useState({ id: 'dijkstra-heap' })
  const [bench, setBench] = useState({ data: null, chartId: 'time_sparse', family: null })
  const [negative, setNegative] = useState({ info: null, mode: 'delivery', from: null, to: null, routeResult: null, cycleResult: null })

  useEffect(() => {
    api
      .campus()
      .then((data) => {
        setCampus(data)
        setFrom(data.default_source)
        setSource(data.default_source)
      })
      .catch((e) => setLoadError(e.message))
  }, [])

  // Theory page links: open another tab (and pick the algorithm to animate).
  function goTo(target, algorithm) {
    if (target === 'animate' && algorithm) setAnimate((s) => ({ ...s, algorithm, anim: null }))
    setTab(target)
  }

  // Clicking a place on the map fills in the active tab's fields.
  function onPlaceClick(id) {
    if (tab === 'route') {
      if (from === null || (from !== null && to !== null)) {
        setFrom(id)
        setTo(null)
      } else {
        setTo(id)
      }
      setRouteResult(null)
    } else if (tab === 'destinations') {
      setSource(id)
    } else if (tab === 'negative') {
      setNegative((s) =>
        s.from === null || s.to !== null ? { ...s, from: id, to: null, routeResult: null } : { ...s, to: id, routeResult: null },
      )
    } else {
      if (source === null) setSource(id)
      else setTarget(id)
    }
  }

  const highlight = useMemo(() => {
    if (tab === 'route') {
      return { route: routeResult?.path, selected: [from, to].filter((x) => x !== null) }
    }
    if (tab === 'destinations' && destResult) {
      const max = Math.max(...destResult.times.map((t) => t.minutes ?? 0))
      const placeColors = {}
      const placeMinutes = {}
      for (const t of destResult.times) {
        placeColors[t.id] = timeColor(t.minutes, max)
        placeMinutes[t.id] = t.minutes
      }
      return { tree: destResult.tree, placeColors, placeMinutes, selected: [source] }
    }
    if (tab === 'destinations') return { selected: [source] }
    if (tab === 'negative') return negativeHighlight(negative)
    if (tab === 'animate') return animateHighlight(animate, setAnimate)
    return { selected: [source, target].filter((x) => x !== null) }
  }, [tab, routeResult, destResult, from, to, source, target, negative, animate])

  if (loadError) return <p className="error page">Could not load the campus map: {loadError}</p>
  if (!campus) return <p className="page">Loading the campus map…</p>

  return (
    <div className="app">
      <aside className="sidebar">
        <header>
          <h1>nustpath</h1>
          <p>Shortest walking routes across NUST H-12</p>
        </header>
        <nav className="tabs">
          {TABS.map((t) => (
            <button key={t.id} type="button" className={tab === t.id ? 'active' : ''} onClick={() => setTab(t.id)}>
              {t.label}
            </button>
          ))}
        </nav>
        <ErrorBoundary key={tab}>
        {tab === 'route' && (
          <RoutePanel
            campus={campus}
            from={from}
            to={to}
            setFrom={setFrom}
            setTo={setTo}
            result={routeResult}
            setResult={setRouteResult}
          />
        )}
        {tab === 'destinations' && (
          <DestinationsPanel
            campus={campus}
            source={source}
            setSource={setSource}
            result={destResult}
            setResult={setDestResult}
          />
        )}
        {tab === 'negative' && <NegativePanel campus={campus} state={negative} setState={setNegative} />}
        {tab === 'animate' && <AnimatePanel campus={campus} state={animate} setState={setAnimate} />}
        {tab === 'theory' && <TheoryPanel state={theory} setState={setTheory} goTo={goTo} />}
        {tab === 'benchmarks' && <BenchmarksPanel state={bench} setState={setBench} />}
        {tab === 'graph' && <GraphPanel campus={campus} state={graph} setState={setGraph} />}
        {tab === 'compare' && (
          <ComparePanel
            campus={campus}
            source={source}
            setSource={setSource}
            target={target}
            setTarget={setTarget}
            result={compareResult}
            setResult={setCompareResult}
          />
        )}
        </ErrorBoundary>
        <footer className="muted small">
          Walking speed 1.4 m/s. Dashed lines are paths added by hand where OpenStreetMap is missing them.
          <br />
          {campus.credit}
        </footer>
      </aside>
      <main>
        <ErrorBoundary key={tab}>
        {tab === 'graph' ? (
          <GraphView graph={graph} />
        ) : tab === 'benchmarks' ? (
          <BenchmarksView state={bench} />
        ) : tab === 'theory' ? (
          <TheoryView state={theory} />
        ) : (
          <CampusMap campus={campus} highlight={highlight} onPlaceClick={onPlaceClick} />
        )}
        </ErrorBoundary>
      </main>
    </div>
  )
}

export default App
