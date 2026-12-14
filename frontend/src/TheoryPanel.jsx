import { Button, Card, Group, SegmentedControl, Stack, Table, Text } from '@mantine/core'
import { IconAlertTriangle, IconChartLine, IconCheck, IconMovie, IconX } from '@tabler/icons-react'
import { THEORY } from './theory'

// F8 sidebar: pick an algorithm; a short "when to use it" summary and links to see it in action.
export default function TheoryPanel({ state, setState, goTo }) {
  const t = THEORY.find((x) => x.id === state.id)
  return (
    <Stack gap="sm">
      <SegmentedControl
        fullWidth
        size="xs"
        value={state.id}
        onChange={(id) => setState({ id })}
        data={THEORY.map((x) => ({ value: x.id, label: x.label }))}
      />
      <Table withTableBorder fz="sm">
        <Table.Tbody>
          <Table.Tr>
            <Table.Td c="dimmed">Time</Table.Td>
            <Table.Td fw={700}>{t.time}</Table.Td>
          </Table.Tr>
          <Table.Tr>
            <Table.Td c="dimmed">Extra space</Table.Td>
            <Table.Td fw={700}>{t.space}</Table.Td>
          </Table.Tr>
        </Table.Tbody>
      </Table>
      <Card>
        <Group gap={6} mb={4}>
          <IconCheck size={18} color="var(--mantine-color-teal-6)" />
          <Text fw={700}>When to use it</Text>
        </Group>
        <Text size="sm" mb="sm">
          {t.use}
        </Text>
        <Group gap={6} mb={4}>
          <IconX size={18} color="var(--mantine-color-red-6)" />
          <Text fw={700}>When not to</Text>
        </Group>
        <Text size="sm">{t.avoid}</Text>
      </Card>
      <Stack gap={6}>
        <Button variant="light" leftSection={<IconMovie size={18} />} onClick={() => goTo('animate', t.id)}>
          Animate {t.label} on the campus
        </Button>
        <Button variant="light" color="navy" leftSection={<IconChartLine size={18} />} onClick={() => goTo('benchmarks')}>
          Benchmark results
        </Button>
        {t.id === 'bellman-ford' && (
          <Button variant="light" color="red" leftSection={<IconAlertTriangle size={18} />} onClick={() => goTo('negative')}>
            Negative weights demo
          </Button>
        )}
      </Stack>
      <Text size="xs" c="dimmed">
        The full write-up (right) is the same text as the project report's algorithm notes.
      </Text>
    </Stack>
  )
}
