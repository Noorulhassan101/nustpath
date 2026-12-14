import {
  Accordion,
  Alert,
  Anchor,
  Badge,
  Button,
  Card,
  FileInput,
  Group,
  NumberInput,
  ScrollArea,
  Select,
  Stack,
  Table,
  Text,
} from '@mantine/core'
import { IconAlertTriangle, IconDice5, IconDownload, IconMovie, IconPlayerPlay, IconRepeat, IconUpload } from '@tabler/icons-react'
import { useState } from 'react'
import { api } from './api'
import Player from './Player'
import { AlgorithmSelect, Counts } from './ui'

const FAMILIES = [
  { value: 'sparse', label: 'Sparse (4 edges per vertex)' },
  { value: 'dense', label: 'Dense (choose a density)' },
  { value: 'negative_edges', label: 'Negative edges, no negative cycle' },
  { value: 'negative_cycle', label: 'With a negative cycle' },
  { value: 'adverse', label: 'Adverse order (Bellman–Ford worst case)' },
]

const fmt = (d) => (d === null || d === undefined ? '∞' : `${Math.round(d * 100) / 100}`)

// F6: run the algorithms on an uploaded or generated graph.
export default function GraphPanel({ campus, state, setState }) {
  const { info, text, algorithm, source, result, anim, showAnimation } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [gen, setGen] = useState({ family: 'sparse', vertices: 20, density: 0.3, seed: 1 })
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function guard(fn) {
    setBusy(true)
    setError(null)
    try {
      await fn()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  const reset = { result: null, anim: null, showAnimation: false, step: 0, playing: false, source: 0 }

  function onUpload(file) {
    if (!file) return
    guard(async () => {
      const content = await file.text()
      const d = await api.graphLoad(content)
      set({ ...reset, info: d, text: content, name: file.name })
    })
  }

  const generate = () =>
    guard(async () => {
      const d = await api.graphGenerate(gen)
      set({ ...reset, info: d, text: d.text, name: `${gen.family}-${gen.vertices}-seed${gen.seed}.txt` })
    })

  const run = () => guard(async () => set({ result: await api.graphRun(text, algorithm, source), showAnimation: false }))

  const animate = () =>
    guard(async () => {
      const data = await api.graphAnimation(text, algorithm, source)
      // The player and its step sentences need a name per vertex (campus animations name places).
      const places = Array.from({ length: info.vertices }, (_, v) => ({ name: `vertex ${v}` }))
      set({ anim: { ...data, places }, showAnimation: true, step: 0, playing: true })
    })

  function download() {
    const url = URL.createObjectURL(new Blob([text], { type: 'text/plain' }))
    const a = document.createElement('a')
    a.href = url
    a.download = state.name || 'graph.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <Stack gap="sm">
      <Text size="sm" c="dimmed">
        Try the algorithms on any graph: upload a file in the standard format (first line: vertices edges; then one edge
        per line: from to weight), or generate one.
      </Text>
      <FileInput
        label="Upload a graph file"
        placeholder="Choose a .txt file"
        accept=".txt,text/plain"
        leftSection={<IconUpload size={18} />}
        onChange={onUpload}
        disabled={busy}
        clearable
      />
      <Accordion variant="contained" radius="md">
        <Accordion.Item value="gen">
          <Accordion.Control icon={<IconDice5 size={18} />}>…or generate a random graph</Accordion.Control>
          <Accordion.Panel>
            <Stack gap="xs">
              <Select label="Family" data={FAMILIES} value={gen.family} allowDeselect={false} onChange={(v) => setGen({ ...gen, family: v })} />
              <Group grow>
                <NumberInput label="Vertices" min={3} max={2000} value={gen.vertices} onChange={(v) => setGen({ ...gen, vertices: v })} />
                {gen.family === 'dense' && (
                  <NumberInput label="Density" min={0.01} max={1} step={0.05} decimalScale={2} value={gen.density} onChange={(v) => setGen({ ...gen, density: v })} />
                )}
                <NumberInput label="Seed" value={gen.seed} onChange={(v) => setGen({ ...gen, seed: v })} />
              </Group>
              <Button variant="light" onClick={generate} loading={busy}>
                Generate
              </Button>
            </Stack>
          </Accordion.Panel>
        </Accordion.Item>
      </Accordion>
      {error && <Alert color="red">{error}</Alert>}

      {info && (
        <Card className="fade-in">
          <Group justify="space-between" mb="xs">
            <Text fw={700} size="sm">
              {state.name}
            </Text>
            <Anchor size="xs" onClick={download}>
              <Group gap={4}>
                <IconDownload size={14} /> Download
              </Group>
            </Anchor>
          </Group>
          <Group gap={6} mb="sm">
            <Badge variant="light">{info.vertices.toLocaleString()} vertices</Badge>
            <Badge variant="light">{info.edges.toLocaleString()} edges</Badge>
            {info.has_negative && (
              <Badge color="red" variant="light">
                negative weights
              </Badge>
            )}
          </Group>
          <Stack gap="xs">
            <AlgorithmSelect value={algorithm} onChange={(a) => set({ algorithm: a, result: null, anim: null, showAnimation: false })} algorithms={campus.algorithms} />
            <NumberInput
              label={`Start vertex (0 to ${info.vertices - 1})`}
              min={0}
              max={info.vertices - 1}
              value={source}
              onChange={(v) => set({ source: v, result: null, anim: null, showAnimation: false })}
            />
            <Group grow>
              <Button leftSection={<IconPlayerPlay size={18} />} onClick={run} loading={busy}>
                Run
              </Button>
              <Button variant="light" leftSection={<IconMovie size={18} />} onClick={animate} disabled={busy || !info.can_animate || !info.drawn}>
                Animate
              </Button>
            </Group>
            {!info.can_animate && (
              <Text size="xs" c="dimmed">
                Too large to animate (animations are limited to {info.limits.animate} vertices).
              </Text>
            )}
          </Stack>
        </Card>
      )}

      {showAnimation && anim && (
        <Card className="fade-in">
          <Player state={state} setState={setState} />
        </Card>
      )}

      {result && !showAnimation && (
        <Card className="fade-in">
          {result.warning && (
            <Alert color="red" icon={<IconAlertTriangle />} mb="sm">
              {result.warning}
            </Alert>
          )}
          {result.negative_cycle ? (
            <Alert color="red" icon={<IconRepeat />} title="Negative cycle detected" mb="sm">
              Cycle <b>{[...result.negative_cycle, result.negative_cycle[0]].join(' → ')}</b> (red in the drawing).
              Shortest paths are not defined.
            </Alert>
          ) : (
            <>
              <Text size="sm" mb="xs">
                Reachable: <b>{result.reachable}</b> of {info.vertices}. Farthest: vertex <b>{result.farthest.vertex}</b> (
                {fmt(result.farthest.distance)}).
              </Text>
              <ScrollArea h={240} mb="xs">
                <Table striped stickyHeader fz="xs">
                  <Table.Thead>
                    <Table.Tr>
                      <Table.Th>Vertex</Table.Th>
                      <Table.Th>Distance</Table.Th>
                      <Table.Th>Route</Table.Th>
                    </Table.Tr>
                  </Table.Thead>
                  <Table.Tbody>
                    {result.rows.map((row) => (
                      <Table.Tr key={row.vertex}>
                        <Table.Td>{row.vertex}</Table.Td>
                        <Table.Td>{fmt(row.distance)}</Table.Td>
                        <Table.Td c="dimmed">
                          {row.path === 'loop' ? 'predecessors loop' : row.path ? row.path.join(' → ') : '—'}
                        </Table.Td>
                      </Table.Tr>
                    ))}
                  </Table.Tbody>
                </Table>
              </ScrollArea>
              {result.rows_truncated && (
                <Text size="xs" c="dimmed" mb="xs">
                  Showing the first {result.rows.length} vertices.
                </Text>
              )}
            </>
          )}
          <Counts result={result} />
        </Card>
      )}
    </Stack>
  )
}
