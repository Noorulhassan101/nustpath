import { Alert, Button, Card, Stack, Table, Text } from '@mantine/core'
import { IconCheck, IconScale, IconX } from '@tabler/icons-react'
import { useState } from 'react'
import { ALGORITHM_LABELS, api, fmtMinutes } from './api'
import PlacePicker from './PlacePicker'

const COUNT_LABELS = {
  relaxations: 'Relaxations',
  scans: 'Array scans',
  heap_pushes: 'Heap pushes',
  heap_pops: 'Heap pops',
  rounds: 'Rounds',
}

// F3: run all three algorithms from the same place on the same graph.
export default function ComparePanel({ campus, source, setSource, target, setTarget, result, setResult }) {
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function runAll() {
    if (source === null) {
      setError('Choose a starting place.')
      return
    }
    setBusy(true)
    setError(null)
    try {
      setResult(await api.compare(source, target))
    } catch (e) {
      setError(e.message)
      setResult(null)
    } finally {
      setBusy(false)
    }
  }

  const keys = result ? Object.keys(COUNT_LABELS).filter((k) => result.results.some((r) => k in r.counts)) : []
  const fastest = result ? Math.min(...result.results.map((r) => r.time_ms)) : null

  return (
    <Stack gap="sm">
      <Text size="sm" c="dimmed">
        Run all three algorithms on the whole campus ({campus.graph.vertices.toLocaleString()} walkway points,{' '}
        {campus.graph.edges.toLocaleString()} edges) and see how differently they work to reach the same answer.
      </Text>
      <PlacePicker label="From" places={campus.places} value={source} onChange={setSource} />
      <PlacePicker label="To (optional)" places={campus.places} value={target} onChange={setTarget} color="orange" clearable />
      <Button size="md" leftSection={<IconScale size={20} />} onClick={runAll} loading={busy}>
        Run all three
      </Button>
      {error && <Alert color="red">{error}</Alert>}
      {result && (
        <Card className="fade-in">
          <Alert
            color={result.distances_match ? 'teal' : 'red'}
            icon={result.distances_match ? <IconCheck /> : <IconX />}
            mb="sm"
          >
            {result.distances_match
              ? 'All three found the same distance to every walkway point.'
              : 'The algorithms disagree on some distances.'}
          </Alert>
          <Table striped withTableBorder fz="xs" verticalSpacing={6}>
            <Table.Thead>
              <Table.Tr>
                <Table.Th />
                {result.results.map((r) => (
                  <Table.Th key={r.algorithm}>{ALGORITHM_LABELS[r.algorithm]}</Table.Th>
                ))}
              </Table.Tr>
            </Table.Thead>
            <Table.Tbody>
              {result.target && (
                <Table.Tr>
                  <Table.Td>To {result.target}</Table.Td>
                  {result.results.map((r) => (
                    <Table.Td key={r.algorithm}>{fmtMinutes(r.minutes_to_target)}</Table.Td>
                  ))}
                </Table.Tr>
              )}
              <Table.Tr>
                <Table.Td>Time</Table.Td>
                {result.results.map((r) => (
                  <Table.Td key={r.algorithm} fw={r.time_ms === fastest ? 700 : 400} c={r.time_ms === fastest ? 'teal' : undefined}>
                    {r.time_ms.toFixed(2)} ms
                  </Table.Td>
                ))}
              </Table.Tr>
              {keys.map((k) => (
                <Table.Tr key={k}>
                  <Table.Td>{COUNT_LABELS[k]}</Table.Td>
                  {result.results.map((r) => (
                    <Table.Td key={r.algorithm}>{k in r.counts ? r.counts[k].toLocaleString() : '—'}</Table.Td>
                  ))}
                </Table.Tr>
              ))}
            </Table.Tbody>
          </Table>
          <Text size="xs" c="dimmed" mt="sm">
            Times are a {result.note}; see Benchmarks for fair timings.
          </Text>
        </Card>
      )}
    </Stack>
  )
}
