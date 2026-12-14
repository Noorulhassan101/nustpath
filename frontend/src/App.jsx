import { Alert, Box, Group, Loader, ScrollArea, Stack, Text, ThemeIcon, Title, Tooltip, UnstyledButton } from '@mantine/core'
import {
  IconAlertTriangle,
  IconBook2,
  IconChartLine,
  IconGraph,
  IconMovie,
  IconRadar2,
  IconRoute,
  IconScale,
} from '@tabler/icons-react'
import { useEffect, useMemo, useState } from 'react'
import AnimatePanel from './AnimatePanel'
import { animateHighlight } from './animateHighlight'
import { api, timeColor } from './api'
import BenchmarksPanel from './BenchmarksPanel'
import BenchmarksView from './BenchmarksView'
import CampusMap from './CampusMap'
import ComparePanel from './ComparePanel'
import DestinationsPanel from './DestinationsPanel'
import ErrorBoundary from './ErrorBoundary'
import GraphPanel from './GraphPanel'
import GraphView from './GraphView'
import Landing from './Landing'
import NegativePanel from './NegativePanel'
import { negativeHighlight } from './negativeHighlight'
import RoutePanel from './RoutePanel'
import TheoryPanel from './TheoryPanel'
import TheoryView from './TheoryView'

const TABS = [
  { id: 'route', label: 'Route', icon: IconRoute, title: 'Find a route' },
  { id: 'destinations', label: 'Explore', icon: IconRadar2, title: 'Everything from one place' },
  { id: 'compare', label: 'Compare', icon: IconScale, title: 'Compare all three algorithms' },
  { id: 'negative', label: 'Negative', icon: IconAlertTriangle, title: 'When Dijkstra fails' },
  { id: 'animate', label: 'Animate', icon: IconMovie, title: 'Watch the algorithms think' },
  { id: 'graph', label: 'Your graph', icon: IconGraph, title: 'Your own graph' },
  { id: 'benchmarks', label: 'Benchmarks', icon: IconChartLine, title: 'Benchmark results' },
  { id: 'theory', label: 'Theory', icon: IconBook2, title: 'How each algorithm works' },
]
const TAB_IDS = TABS.map((t) => t.id)

// Simple hash routing: #/ is the home page, #/app/<tab> opens a tool.
function readHash() {
  const m = window.location.hash.match(/^#\/app\/([a-z]+)/)
  return m && TAB_IDS.includes(m[1]) ? { page: 'app', tab: m[1] } : { page: 'home', tab: 'route' }
}

function Logo({ onClick, dark = false }) {
  return (
    <UnstyledButton onClick={onClick} aria-label="nustpath home">
      <Group gap={8} wrap="nowrap">
        <ThemeIcon size={34} radius="md" variant="gradient" gradient={{ from: 'teal.5', to: 'cyan.7', deg: 135 }}>
          <IconRoute size={20} />
        </ThemeIcon>
        <Text fw={800} fz={20} c={dark ? 'white' : 'navy.9'} style={{ letterSpacing: -0.5 }}>
          nustpath
        </Text>
      </Group>
    </UnstyledButton>
  )
}

function App() {
  const [{ page, tab }, setRoute] = useState(readHash)
  const [campus, setCampus] = useState(null)
  const [loadError, setLoadError] = useState(null)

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
    const onHash = () => setRoute(readHash())
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])

  useEffect(() => {
    if (page !== 'app' || campus) return
    api
      .campus()
      .then((data) => {
        setCampus(data)
        setFrom((f) => f ?? data.default_source)
        setSource((s) => s ?? data.default_source)
      })
      .catch((e) => setLoadError(e.message))
  }, [page, campus])

  const openTab = (t) => {
    window.location.hash = `#/app/${t}`
  }
  const goHome = () => {
    window.location.hash = '#/'
  }

  // Theory page links: open another tab (and pick the algorithm to animate).
  function goTo(t, algorithm) {
    if (t === 'animate' && algorithm) setAnimate((s) => ({ ...s, algorithm, anim: null }))
    openTab(t)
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

  const pinsFor = (a, b) =>
    [a !== null && a !== undefined && { id: a, kind: 'start' }, b !== null && b !== undefined && { id: b, kind: 'end' }].filter(Boolean)

  const highlight = useMemo(() => {
    if (tab === 'route') {
      return { route: routeResult?.path, selected: [from, to].filter((x) => x !== null), pins: pinsFor(from, to), fit: routeResult?.path }
    }
    if (tab === 'destinations' && destResult) {
      const max = Math.max(...destResult.times.map((t) => t.minutes ?? 0))
      const placeColors = {}
      const placeMinutes = {}
      for (const t of destResult.times) {
        placeColors[t.id] = timeColor(t.minutes, max)
        placeMinutes[t.id] = t.minutes
      }
      return { tree: destResult.tree, placeColors, placeMinutes, selected: [source], pins: pinsFor(source, null) }
    }
    if (tab === 'destinations') return { selected: [source], pins: pinsFor(source, null) }
    if (tab === 'negative') {
      const h = negativeHighlight(negative)
      if (negative.mode === 'delivery') {
        return { ...h, pins: pinsFor(negative.from, negative.to), fit: negative.routeResult?.bellman_ford.path }
      }
      return { ...h, fit: negative.cycleResult?.cycle }
    }
    if (tab === 'animate') return animateHighlight(animate, setAnimate)
    return { selected: [source, target].filter((x) => x !== null), pins: pinsFor(source, target) }
  }, [tab, routeResult, destResult, from, to, source, target, negative, animate])

  if (page === 'home') {
    return <Landing open={openTab} />
  }

  const current = TABS.find((t) => t.id === tab)

  return (
    <div className="app">
      <header className="topbar">
        <Logo onClick={goHome} />
        <ScrollArea type="never" className="nav-scroll">
          <Group gap={4} wrap="nowrap" className="nav">
            {TABS.map((t) => (
              <Tooltip key={t.id} label={t.title} openDelay={400}>
                <UnstyledButton className={`nav-item ${t.id === tab ? 'active' : ''}`} onClick={() => openTab(t.id)}>
                  <t.icon size={18} stroke={1.8} />
                  <span>{t.label}</span>
                </UnstyledButton>
              </Tooltip>
            ))}
          </Group>
        </ScrollArea>
      </header>
      <div className="workspace">
        <aside className="sidebar">
          <Title order={3} mb="sm" className="panel-title">
            {current.title}
          </Title>
          {loadError && (
            <Alert color="red" title="Could not load the campus map">
              {loadError}
            </Alert>
          )}
          {!campus && !loadError && (
            <Group>
              <Loader size="sm" /> <Text c="dimmed">Loading the campus…</Text>
            </Group>
          )}
          {campus && (
            <ErrorBoundary key={tab}>
              <div className="panel-enter" key={tab}>
                {tab === 'route' && (
                  <RoutePanel campus={campus} from={from} to={to} setFrom={setFrom} setTo={setTo} result={routeResult} setResult={setRouteResult} />
                )}
                {tab === 'destinations' && (
                  <DestinationsPanel campus={campus} source={source} setSource={setSource} result={destResult} setResult={setDestResult} />
                )}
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
                {tab === 'negative' && <NegativePanel campus={campus} state={negative} setState={setNegative} />}
                {tab === 'animate' && <AnimatePanel campus={campus} state={animate} setState={setAnimate} />}
                {tab === 'graph' && <GraphPanel campus={campus} state={graph} setState={setGraph} />}
                {tab === 'benchmarks' && <BenchmarksPanel state={bench} setState={setBench} />}
                {tab === 'theory' && <TheoryPanel state={theory} setState={setTheory} goTo={goTo} />}
              </div>
            </ErrorBoundary>
          )}
          <Stack gap={2} mt="auto" pt="md" className="sidebar-foot">
            <Text size="xs" c="dimmed">
              Walking speed 1.4 m/s · dashed lines are paths added by hand where OpenStreetMap misses them
            </Text>
            <Text size="xs" c="dimmed">
              Map data © OpenStreetMap contributors (ODbL) · basemap © CARTO
            </Text>
          </Stack>
        </aside>
        <Box component="main" className="main-view">
          <ErrorBoundary key={tab}>
            {tab === 'graph' ? (
              <GraphView graph={graph} />
            ) : tab === 'benchmarks' ? (
              <BenchmarksView state={bench} />
            ) : tab === 'theory' ? (
              <TheoryView state={theory} />
            ) : campus ? (
              <CampusMap campus={campus} highlight={highlight} onPlaceClick={onPlaceClick} />
            ) : null}
          </ErrorBoundary>
        </Box>
      </div>
    </div>
  )
}

export default App
