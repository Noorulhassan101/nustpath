import { Alert, Button, Card, SegmentedControl, Stack, Table, Text } from '@mantine/core'
import { IconAlertTriangle, IconPlayerPlay, IconRepeat } from '@tabler/icons-react'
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

  if (!info) return <Text c="dimmed">{error ?? 'Loading…'}</Text>

  return (
    <Stack gap="sm">
      <SegmentedControl
        fullWidth
        value={mode}
        onChange={(m) => set({ mode: m })}
        data={[
          { value: 'delivery', label: 'Delivery map' },
          { value: 'cycle', label: 'Negative-cycle map' },
        ]}
      />
      {mode === 'delivery' ? (
        <>
          <Text size="sm" c="dimmed">
            A courier is paid for 5 deliveries (purple arrows), so those one-way legs cost <b>less than nothing</b>.
            Dijkstra settles places too early and misses some of these shortcuts; Bellman–Ford does not.
          </Text>
          <PlacePicker label="From" places={campus.places} value={from} onChange={(id) => set({ from: id })} />
          <PlacePicker label="To" places={campus.places} value={to} onChange={(id) => set({ to: id })} color="gold" />
          <Button size="md" leftSection={<IconPlayerPlay size={20} />} onClick={run} loading={busy}>
            Run Dijkstra and Bellman–Ford
          </Button>
        </>
      ) : (
        <>
          <Text size="sm" c="dimmed">
            The same map plus one more paid leg, back from SEECS to Concordia 2. Going round C2 → SEECS → C2 now earns
            money every lap: a <b>negative cycle</b>, so "shortest path" has no answer. Bellman–Ford detects it.
          </Text>
          <Button size="md" color="red" leftSection={<IconRepeat size={20} />} onClick={run} loading={busy}>
            Run Bellman–Ford from Concordia 2
          </Button>
        </>
      )}
      {error && <Alert color="red">{error}</Alert>}

      {mode === 'delivery' && routeResult && (
        <Card className="fade-in">
          <Text fw={700} mb="xs">
            {routeResult.from} → {routeResult.to}
          </Text>
          <Alert color="red" icon={<IconAlertTriangle />} mb="sm">
            {routeResult.warning}
          </Alert>
          <Table withTableBorder fz="sm">
            <Table.Thead>
              <Table.Tr>
                <Table.Th />
                <Table.Th>
                  <span className="swatch orange" /> Dijkstra
                </Table.Th>
                <Table.Th>
                  <span className="swatch green" /> Bellman–Ford
                </Table.Th>
              </Table.Tr>
            </Table.Thead>
            <Table.Tbody>
              <Table.Tr>
                <Table.Td>Cost</Table.Td>
                <Table.Td c={routeResult.dijkstra_wrong ? 'red' : undefined} fw={700}>
                  {fmtMinutes(routeResult.dijkstra.minutes)}
                </Table.Td>
                <Table.Td c="nust.8" fw={700}>
                  {fmtMinutes(routeResult.bellman_ford.minutes)}
                </Table.Td>
              </Table.Tr>
              <Table.Tr>
                <Table.Td>Time</Table.Td>
                <Table.Td>{routeResult.dijkstra.time_ms.toFixed(2)} ms</Table.Td>
                <Table.Td>{routeResult.bellman_ford.time_ms.toFixed(2)} ms</Table.Td>
              </Table.Tr>
            </Table.Tbody>
          </Table>
          <Text size="sm" mt="sm" c={routeResult.dijkstra_wrong ? 'red' : 'nust.8'} fw={600}>
            {routeResult.dijkstra_wrong
              ? `Dijkstra is wrong by ${routeResult.difference_minutes.toFixed(2)} min: it missed a cheaper route through a paid delivery.`
              : 'Here Dijkstra happens to be right, but nothing guarantees it on this map.'}
          </Text>
          {routeResult.dijkstra.path === null && (
            <Text size="xs" c="dimmed">
              Dijkstra's predecessors loop, so it cannot even draw its route.
            </Text>
          )}
        </Card>
      )}

      {mode === 'cycle' && cycleResult && (
        <Card className="fade-in">
          {cycleResult.has_negative_cycle ? (
            <>
              <Alert color="red" icon={<IconRepeat />} title="Negative cycle detected" mb="sm">
                Loop: <b>{cycleResult.cycle_places.join(' → ')}</b> and back, costing{' '}
                <b>{cycleResult.cycle_cost.toFixed(2)} min</b> per lap (red on the map).
              </Alert>
              <Text size="sm" c="dimmed">
                You could lap the loop forever and the cost keeps falling, so shortest paths are not defined.
                Bellman–Ford reports this instead of distances; Dijkstra cannot detect it.
              </Text>
              <Text size="xs" c="dimmed" mt="xs">
                Bellman–Ford: {cycleResult.counts.rounds} rounds, {cycleResult.counts.relaxations.toLocaleString()}{' '}
                relaxations, {cycleResult.time_ms.toFixed(1)} ms.
              </Text>
            </>
          ) : (
            <Alert color="nust">No negative cycle reachable from {cycleResult.source}.</Alert>
          )}
        </Card>
      )}
    </Stack>
  )
}
