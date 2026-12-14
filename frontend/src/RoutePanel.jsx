import { ActionIcon, Alert, Button, Card, Group, Stack, Text, Timeline, Tooltip } from '@mantine/core'
import { IconArrowsExchange, IconFlag, IconMapPin, IconRoute, IconWalk } from '@tabler/icons-react'
import { useState } from 'react'
import { api } from './api'
import PlacePicker from './PlacePicker'
import { AlgorithmSelect, Counts, Stat } from './ui'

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

  function swap() {
    setFrom(to)
    setTo(from)
    setResult(null)
  }

  return (
    <Stack gap="sm">
      <Text size="sm" c="dimmed">
        Pick two places, or click a start and then a destination on the map.
      </Text>
      <Group align="flex-end" gap={6} wrap="nowrap">
        <Stack gap={6} style={{ flex: 1 }}>
          <PlacePicker label="From" places={campus.places} value={from} onChange={setFrom} color="teal" />
          <PlacePicker label="To" places={campus.places} value={to} onChange={setTo} color="orange" />
        </Stack>
        <Tooltip label="Swap start and destination">
          <ActionIcon variant="light" size="lg" mb={22} onClick={swap} aria-label="Swap">
            <IconArrowsExchange size={18} style={{ transform: 'rotate(90deg)' }} />
          </ActionIcon>
        </Tooltip>
      </Group>
      <AlgorithmSelect value={algorithm} onChange={setAlgorithm} algorithms={campus.algorithms} />
      <Button size="md" leftSection={<IconRoute size={20} />} onClick={findRoute} loading={busy}>
        Find route
      </Button>
      {error && <Alert color="red">{error}</Alert>}
      {result && (
        <Card className="fade-in" padding="md">
          <Group grow mb="sm">
            <Stat label="Walking time" value={result.minutes} unit="min" />
            <Stat label="Distance" value={result.metres} unit="m" digits={0} color="navy" />
          </Group>
          <Timeline active={2} bulletSize={22} lineWidth={2} color="teal">
            <Timeline.Item bullet={<IconMapPin size={13} />} title={result.from} />
            <Timeline.Item bullet={<IconWalk size={13} />} title="On the way">
              <Text size="sm" c="dimmed">
                {result.places_passed.length ? result.places_passed.join(' → ') : 'No other places on the way'}
              </Text>
            </Timeline.Item>
            <Timeline.Item bullet={<IconFlag size={13} />} title={result.to} color="orange" />
          </Timeline>
          <Text size="xs" c="dimmed" mt="md" mb={4}>
            How it was computed (single run):
          </Text>
          <Counts result={result} />
        </Card>
      )}
    </Stack>
  )
}
