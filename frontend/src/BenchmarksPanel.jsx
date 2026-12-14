import { Alert, Card, List, Paper, SegmentedControl, Select, Stack, Text, ThemeIcon } from '@mantine/core'
import { IconBulb } from '@tabler/icons-react'
import { useEffect, useState } from 'react'
import { api } from './api'
import { CHARTS, FINDINGS } from './benchmarks'

// F7 sidebar: pick a chart, read the findings and how the numbers were measured.
export default function BenchmarksPanel({ state, setState }) {
  const { data, chartId, family } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const [error, setError] = useState(null)

  useEffect(() => {
    if (data) return
    api
      .benchmarks()
      .then((d) => setState((s) => ({ ...s, data: d })))
      .catch((e) => setError(e.message))
  }, [data, setState])

  const chart = CHARTS.find((c) => c.id === chartId)
  const env = data?.environment

  return (
    <Stack gap="sm">
      <Text size="sm" c="dimmed">
        Measured on a laptop (not this web server): every configuration timed 10 times, median shown.
      </Text>
      <Select
        label="Chart"
        allowDeselect={false}
        value={chartId}
        onChange={(v) => set({ chartId: v, family: null })}
        data={CHARTS.map((c) => ({ value: c.id, label: c.title }))}
      />
      {chart.familySwitch && (
        <SegmentedControl fullWidth value={family ?? chart.family} onChange={(f) => set({ family: f })} data={chart.familySwitch} />
      )}
      <Paper className="explain" radius="md" p="sm">
        <Text size="sm">{chart.note}</Text>
      </Paper>
      {error && <Alert color="red">{error}</Alert>}
      <Card>
        <Text fw={700} mb="xs">
          What we found
        </Text>
        <List
          spacing="xs"
          size="sm"
          icon={
            <ThemeIcon size={20} radius="xl" variant="light">
              <IconBulb size={13} />
            </ThemeIcon>
          }
        >
          {FINDINGS.map((f) => (
            <List.Item key={f}>{f}</List.Item>
          ))}
        </List>
        <Alert variant="light" color="nust" mt="md" p="xs">
          <Text size="sm">
            <b>Use</b> the heap version whenever all weights are non-negative, and Bellman–Ford whenever negative weights
            may appear.
          </Text>
        </Alert>
      </Card>
      {env && (
        <Text size="xs" c="dimmed">
          <b>How it was measured:</b> {env.processor} ({env.cpu_count} logical CPUs), {env.os}, Python {env.python}.{' '}
          {env.repetitions} timed runs after {env.warmups} warm-ups per configuration; garbage collector paused; only the
          algorithm call timed; memory from a separate tracemalloc run. Run on {env.date_utc.slice(0, 10)}.
        </Text>
      )}
    </Stack>
  )
}
