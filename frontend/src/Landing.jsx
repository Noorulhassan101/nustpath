import { Badge, Box, Button, Card, Container, Group, SimpleGrid, Stack, Text, ThemeIcon, Title } from '@mantine/core'
import {
  IconAlertTriangle,
  IconArrowRight,
  IconBook2,
  IconChartLine,
  IconGraph,
  IconMovie,
  IconRadar2,
  IconRoute,
  IconScale,
} from '@tabler/icons-react'
import { useEffect, useMemo, useState } from 'react'
import { api } from './api'

const W = 1000
const H = 760

// Routes the hero animation cycles through (real campus routes, computed by the Python API).
const DEMO_ROUTES = [
  ['SEECS UG Block', 'NUST Central Library'],
  ['Gate 1 (Main Gate)', 'NUST Business School (NBS)'],
  ['Concordia 2 (C2)', 'Sports Complex'],
  ['SMME', 'Rumi Hostel I'],
]

const FEATURES = [
  { tab: 'route', icon: IconRoute, title: 'Route finder', text: 'Pick any two of 107 campus places and get the fastest walk, drawn on the map.' },
  { tab: 'destinations', icon: IconRadar2, title: 'Everything from one place', text: 'See how far every building is from yours, coloured near to far.' },
  { tab: 'animate', icon: IconMovie, title: 'Watch the algorithms think', text: 'Step through Dijkstra and Bellman–Ford, one decision at a time.' },
  { tab: 'compare', icon: IconScale, title: 'Compare all three', text: 'Same campus, three algorithms: same answer, very different work.' },
  { tab: 'negative', icon: IconAlertTriangle, title: 'When Dijkstra fails', text: 'Paid deliveries make some costs negative. Watch Dijkstra get it wrong.' },
  { tab: 'graph', icon: IconGraph, title: 'Your own graph', text: 'Upload or generate any graph and run every algorithm on it.' },
  { tab: 'benchmarks', icon: IconChartLine, title: 'Benchmarks', text: 'Which algorithm is fastest, on which graphs, and why. Measured, not guessed.' },
  { tab: 'theory', icon: IconBook2, title: 'Theory', text: 'Pseudocode, proofs and complexity for each algorithm, in plain words.' },
]

const ALGORITHMS = [
  { name: 'Dijkstra (binary heap)', bound: 'O((V + E) log V)', verdict: 'Fastest on every graph we tested without negative weights.', color: 'nust' },
  { name: 'Dijkstra (array)', bound: 'O(V²)', verdict: 'Simple; scans every place each step. Never the fastest in our tests.', color: 'gold' },
  { name: 'Bellman–Ford', bound: 'O(V · E)', verdict: 'The only one correct with negative weights, and it detects negative cycles.', color: 'red' },
]

// The campus drawn as an SVG: walkways, places, and a route that draws itself, cycling through demo routes.
function HeroMap() {
  const [campus, setCampus] = useState(null)
  const [routes, setRoutes] = useState([])
  const [i, setI] = useState(0)

  useEffect(() => {
    let alive = true
    api.campus().then(async (c) => {
      if (!alive) return
      setCampus(c)
      const id = (name) => c.places.find((p) => p.name === name)?.id
      const found = await Promise.all(
        DEMO_ROUTES.map(([a, b]) => api.route(id(a), id(b), 'dijkstra-heap').catch(() => null)),
      )
      if (alive) setRoutes(found.filter(Boolean))
    })
    return () => {
      alive = false
    }
  }, [])

  useEffect(() => {
    if (!routes.length) return undefined
    const timer = setInterval(() => setI((k) => (k + 1) % routes.length), 4200)
    return () => clearInterval(timer)
  }, [routes])

  const view = useMemo(() => {
    if (!campus) return null
    const pts = campus.walkways.flat()
    const lats = pts.map((p) => p[0])
    const lons = pts.map((p) => p[1])
    const [la0, la1, lo0, lo1] = [Math.min(...lats), Math.max(...lats), Math.min(...lons), Math.max(...lons)]
    const kx = Math.cos((((la0 + la1) / 2) * Math.PI) / 180)
    const s = Math.min((W - 40) / ((lo1 - lo0) * kx), (H - 40) / (la1 - la0))
    const ox = (W - (lo1 - lo0) * kx * s) / 2
    const oy = (H - (la1 - la0) * s) / 2
    const xy = ([lat, lon]) => [ox + (lon - lo0) * kx * s, oy + (la1 - lat) * s]
    const d = (segs) => segs.map((seg) => seg.map((p, j) => `${j ? 'L' : 'M'}${xy(p).map((v) => v.toFixed(1)).join(' ')}`).join('')).join('')
    return { xy, walk: d(campus.walkways) + d(campus.manual_links) }
  }, [campus])

  if (!view) return <div className="hero-map" />
  const route = routes[i]
  const routeD = route ? route.path.map((p, j) => `${j ? 'L' : 'M'}${view.xy(p).map((v) => v.toFixed(1)).join(' ')}`).join('') : null
  const [sx, sy] = route ? view.xy(route.path[0]) : [0, 0]
  const [ex, ey] = route ? view.xy(route.path[route.path.length - 1]) : [0, 0]

  return (
    <div className="hero-map">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Animated route across the NUST campus">
        <path d={view.walk} className="hero-walkways" />
        {campus.places.map((p) => {
          const [x, y] = view.xy([p.lat, p.lon])
          return <circle key={p.id} cx={x} cy={y} r={3.2} className="hero-place" />
        })}
        {route && (
          <g key={i}>
            <path d={routeD} className="hero-route-glow" pathLength="1" />
            <path d={routeD} className="hero-route" pathLength="1" />
            <circle cx={sx} cy={sy} r={9} className="hero-pin start" />
            <circle cx={sx} cy={sy} r={9} className="hero-pulse start" />
            <circle cx={ex} cy={ey} r={9} className="hero-pin end" />
            <circle cx={ex} cy={ey} r={9} className="hero-pulse end" />
          </g>
        )}
      </svg>
      {route && (
        <div key={`label-${i}`} className="hero-route-label">
          <Text size="sm" fw={600} c="nust.9">
            {route.from} → {route.to}
          </Text>
          <Text size="xs" c="sky.7">
            {route.minutes.toFixed(1)} min walk · {route.metres} m
          </Text>
        </div>
      )}
    </div>
  )
}

export default function Landing({ open }) {
  return (
    <Box className="landing">
      <section className="hero">
        <Container size="xl" className="hero-inner">
          <Stack gap="lg" className="hero-text">
            <Badge size="lg" variant="light" color="nust" radius="sm" className="hero-badge">
              NUST H-12 · shortest paths, explained
            </Badge>
            <Title order={1} className="hero-title">
              Find the fastest way <span className="accent">across NUST</span>
            </Title>
            <Text size="xl" c="gray.7" maw={560}>
              Walking routes between 107 campus places, worked out by three classic shortest-path algorithms. Then watch
              how each one finds the answer, and when one of them gets it wrong.
            </Text>
            <Group>
              <Button size="lg" rightSection={<IconArrowRight size={20} />} onClick={() => open('route')}>
                Find a route
              </Button>
              <Button size="lg" variant="outline" color="nust" leftSection={<IconMovie size={20} />} onClick={() => open('animate')}>
                See how it works
              </Button>
            </Group>
            <Group gap="xl" mt="sm">
              {[
                ['107', 'campus places'],
                ['3,210', 'walkway points'],
                ['3', 'algorithms compared'],
              ].map(([n, label]) => (
                <div key={label}>
                  <Text fz={28} fw={800} c="nust.8" lh={1}>
                    {n}
                  </Text>
                  <Text size="sm" c="gray.6">
                    {label}
                  </Text>
                </div>
              ))}
            </Group>
          </Stack>
          <HeroMap />
        </Container>
      </section>

      <Container size="xl" py={60}>
        <Title order={2} ta="center" mb={6}>
          Everything you can do
        </Title>
        <Text ta="center" c="dimmed" mb={36}>
          Every answer comes from the same Python code that is tested and benchmarked.
        </Text>
        <SimpleGrid cols={{ base: 1, sm: 2, lg: 4 }} spacing="lg">
          {FEATURES.map((f) => (
            <Card key={f.tab} className="feature-card" padding="lg" onClick={() => open(f.tab)}>
              <ThemeIcon size={44} radius="md" variant="light" mb="md">
                <f.icon size={24} />
              </ThemeIcon>
              <Text fw={700} mb={4}>
                {f.title}
              </Text>
              <Text size="sm" c="dimmed">
                {f.text}
              </Text>
            </Card>
          ))}
        </SimpleGrid>
      </Container>

      <Box className="algo-strip" py={56}>
        <Container size="xl">
          <Title order={2} ta="center" mb={36}>
            Three algorithms, one question: <span className="accent-dark">which is best, and when?</span>
          </Title>
          <SimpleGrid cols={{ base: 1, md: 3 }} spacing="lg">
            {ALGORITHMS.map((a) => (
              <Card key={a.name} padding="lg" className="algo-card">
                <Group justify="space-between" mb="sm">
                  <Text fw={800}>{a.name}</Text>
                  <Badge color={a.color} variant="light">
                    {a.bound}
                  </Badge>
                </Group>
                <Text size="sm">{a.verdict}</Text>
              </Card>
            ))}
          </SimpleGrid>
          <Group justify="center" mt={36}>
            <Button size="md" variant="light" rightSection={<IconArrowRight size={18} />} onClick={() => open('benchmarks')}>
              See the benchmark results
            </Button>
          </Group>
        </Container>
      </Box>

      <footer className="landing-footer">
        <Container size="xl">
          <Group justify="space-between">
            <Text size="sm" c="gray.4">
              nustpath · CS-251 Design and Analysis of Algorithms, NUST SEECS · Fall 2026
            </Text>
            <Text size="sm" c="gray.5">
              Map data © OpenStreetMap contributors (ODbL)
            </Text>
          </Group>
        </Container>
      </footer>
    </Box>
  )
}
