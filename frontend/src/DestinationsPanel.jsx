import { Alert, Button, Card, Group, List, Stack, Text, ThemeIcon } from '@mantine/core'
import { IconRadar2 } from '@tabler/icons-react'
import { useState } from 'react'
import { api, fmtMinutes, timeColor } from './api'
import PlacePicker from './PlacePicker'
import { AlgorithmSelect, Counts } from './ui'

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
    <Stack gap="sm">
      <Text size="sm" c="dimmed">
        How far is everything from one place? Every place is coloured by walking time, and the blue lines show the
        shortest route to each.
      </Text>
      <PlacePicker label="From" places={campus.places} value={source} onChange={setSource} />
      <AlgorithmSelect value={algorithm} onChange={setAlgorithm} algorithms={campus.algorithms} />
      <Button size="md" leftSection={<IconRadar2 size={20} />} onClick={show} loading={busy}>
        Show all destinations
      </Button>
      {error && <Alert color="red">{error}</Alert>}
      {result && (
        <Card className="fade-in">
          <Text fw={700} mb={6}>
            From {result.source}
          </Text>
          <div className="gradient-bar" />
          <Group justify="space-between" mb="md">
            <Text size="xs" c="dimmed">
              0 min
            </Text>
            <Text size="xs" c="dimmed">
              {Math.round(max / 2)} min
            </Text>
            <Text size="xs" c="dimmed">
              {Math.round(max)} min
            </Text>
          </Group>
          <Text size="sm" fw={600} mb={4}>
            Farthest places
          </Text>
          <List spacing={4} size="sm" mb="md">
            {result.times
              .slice(-5)
              .reverse()
              .map((t) => (
                <List.Item
                  key={t.id}
                  icon={<ThemeIcon size={10} radius="xl" style={{ background: timeColor(t.minutes, max) }} />}
                >
                  {t.name} <Text span c="dimmed">{fmtMinutes(t.minutes)}</Text>
                </List.Item>
              ))}
          </List>
          <Counts result={result} />
        </Card>
      )}
    </Stack>
  )
}
