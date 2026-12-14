import { Badge, Group, Paper, Select, Text } from '@mantine/core'
import { ALGORITHM_LABELS } from './api'
import { useCountUp } from './useCountUp'

const ALGORITHM_HINTS = {
  'dijkstra-heap': 'O((V+E) log V) · fastest here',
  'dijkstra-array': 'O(V²) · scans every place',
  'bellman-ford': 'O(V·E) · handles negative weights',
}

export function AlgorithmSelect({ value, onChange, algorithms }) {
  return (
    <Select
      label="Algorithm"
      value={value}
      onChange={(v) => v && onChange(v)}
      allowDeselect={false}
      data={algorithms.map((a) => ({ value: a, label: ALGORITHM_LABELS[a] ?? a }))}
      renderOption={({ option }) => (
        <div>
          <Text size="sm">{option.label}</Text>
          <Text size="xs" c="dimmed">
            {ALGORITHM_HINTS[option.value]}
          </Text>
        </div>
      )}
    />
  )
}

export function Stat({ label, value, unit, digits = 1, color = 'nust.8' }) {
  const shown = useCountUp(value)
  return (
    <Paper withBorder radius="lg" p="sm" className="stat">
      <Text size="xs" c="dimmed" tt="uppercase" fw={600}>
        {label}
      </Text>
      <Group gap={4} align="baseline">
        <Text fz={28} fw={800} c={color}>
          {value === null || value === undefined ? '—' : shown.toFixed(digits)}
        </Text>
        <Text size="sm" c="dimmed">
          {unit}
        </Text>
      </Group>
    </Paper>
  )
}

export function Counts({ result }) {
  return (
    <Group gap={6}>
      <Badge variant="light" color="gray">
        {ALGORITHM_LABELS[result.algorithm]}
      </Badge>
      <Badge variant="light" color="gray">
        {result.time_ms.toFixed(2)} ms
      </Badge>
      {Object.entries(result.counts).map(([k, v]) => (
        <Badge key={k} variant="outline" color="gray">
          {k.replace('_', ' ')} {v.toLocaleString()}
        </Badge>
      ))}
    </Group>
  )
}
