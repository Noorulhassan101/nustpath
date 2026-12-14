import { Alert, Button, Card, Select, Stack, Text } from '@mantine/core'
import { IconMovie } from '@tabler/icons-react'
import { useState } from 'react'
import { ALGORITHM_LABELS, api } from './api'
import Player from './Player'
import { AlgorithmSelect } from './ui'

// F5: step-by-step animation of an algorithm on the 61-place small graph.
export default function AnimatePanel({ campus, state, setState }) {
  const { anim, algorithm, source } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function load() {
    setBusy(true)
    setError(null)
    try {
      const data = await api.animation(algorithm, source)
      set({ anim: data, step: 0, playing: true, source: data.source, places: data.places })
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  const smallPlaces = state.places ?? null // kept after the first load so the Start list stays visible

  return (
    <Stack gap="sm">
      <Text size="sm" c="dimmed">
        Watch an algorithm think, one step at a time, on a simplified campus of 61 places. Dijkstra settles the closest
        place each step; Bellman–Ford relaxes every edge once per round.
      </Text>
      <AlgorithmSelect value={algorithm} onChange={(a) => set({ algorithm: a, anim: null })} algorithms={campus.algorithms} />
      {smallPlaces && (
        <Select
          label="Start"
          searchable
          allowDeselect={false}
          value={source === null ? null : String(source)}
          onChange={(v) => set({ source: Number(v), anim: null })}
          data={smallPlaces.map((p) => ({ value: String(p.vertex), label: p.name }))}
        />
      )}
      {!anim && (
        <Button size="md" leftSection={<IconMovie size={20} />} onClick={load} loading={busy}>
          Start animation
        </Button>
      )}
      {error && <Alert color="red">{error}</Alert>}
      {anim && (
        <Card className="fade-in">
          <Text fw={700} mb="sm">
            {ALGORITHM_LABELS[anim.algorithm]} from {anim.places[anim.source].name}
          </Text>
          <Player state={state} setState={setState} />
          <Text size="xs" c="dimmed" mt="sm">
            Totals: {Object.entries(anim.counts).map(([k, v]) => `${k.replace('_', ' ')} ${v.toLocaleString()}`).join(', ')}
          </Text>
        </Card>
      )}
    </Stack>
  )
}
