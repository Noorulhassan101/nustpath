import { ActionIcon, Button, Group, Paper, Slider, Stack, Text } from '@mantine/core'
import {
  IconPlayerPauseFilled,
  IconPlayerPlayFilled,
  IconPlayerSkipBackFilled,
  IconPlayerSkipForwardFilled,
  IconPlayerTrackNextFilled,
  IconPlayerTrackPrevFilled,
} from '@tabler/icons-react'
import { useEffect } from 'react'
import { describe } from './animation'

// Play/pause, step and speed controls for a recorded trace. `state` holds { anim, step, playing, speed }.
export default function Player({ state, setState }) {
  const { anim, step, playing, speed } = state
  const set = (patch) => setState((s) => ({ ...s, ...patch }))
  const total = anim.steps.length

  // Advance one step at a time while playing.
  useEffect(() => {
    if (!playing) return undefined
    const timer = setInterval(() => {
      setState((s) => {
        if (!s.anim || s.step >= s.anim.steps.length) return { ...s, playing: false }
        return { ...s, step: s.step + 1 }
      })
    }, 1000 / speed)
    return () => clearInterval(timer)
  }, [playing, speed, setState])

  const isDijkstra = anim.steps[0]?.settled !== undefined

  return (
    <Stack gap="xs">
      <Group gap={6} wrap="nowrap">
        <ActionIcon variant="default" size="lg" title="Back to start" onClick={() => set({ step: 0, playing: false })}>
          <IconPlayerSkipBackFilled size={16} />
        </ActionIcon>
        <ActionIcon variant="default" size="lg" title="Step back" onClick={() => set({ step: Math.max(0, step - 1), playing: false })}>
          <IconPlayerTrackPrevFilled size={16} />
        </ActionIcon>
        <Button
          style={{ flex: 1 }}
          leftSection={playing ? <IconPlayerPauseFilled size={18} /> : <IconPlayerPlayFilled size={18} />}
          onClick={() => set({ playing: !playing, step: step >= total ? 0 : step })}
        >
          {playing ? 'Pause' : step >= total ? 'Replay' : 'Play'}
        </Button>
        <ActionIcon variant="default" size="lg" title="Step forward" onClick={() => set({ step: Math.min(total, step + 1), playing: false })}>
          <IconPlayerTrackNextFilled size={16} />
        </ActionIcon>
        <ActionIcon variant="default" size="lg" title="Jump to end" onClick={() => set({ step: total, playing: false })}>
          <IconPlayerSkipForwardFilled size={16} />
        </ActionIcon>
      </Group>
      <Slider min={0} max={total} value={step} onChange={(v) => set({ step: v, playing: false })} label={(v) => `Step ${v}`} />
      <Group justify="space-between">
        <Text size="xs" c="dimmed">
          Step {step} of {total}
        </Text>
        <Group gap={6}>
          <Text size="xs" c="dimmed">
            Speed
          </Text>
          <Slider
            w={110}
            size="sm"
            min={0.5}
            max={4}
            step={0.5}
            value={speed}
            onChange={(v) => set({ speed: v })}
            label={(v) => `${v} steps/s`}
          />
        </Group>
      </Group>
      <Paper className="explain" radius="md" p="sm">
        <Text size="sm">{describe(anim, step)}</Text>
      </Paper>
      <div className="legend-list">
        {isDijkstra ? (
          <>
            <span><i style={{ background: '#dc2626' }} /> settled now</span>
            <span><i style={{ background: '#1e3a8a' }} /> settled (final)</span>
            <span><i style={{ background: '#facc15' }} /> reached</span>
          </>
        ) : (
          <span><i style={{ background: '#facc15' }} /> reached so far</span>
        )}
        <span><i style={{ background: '#d1d5db' }} /> not reached (∞)</span>
        <span><i className="bar" style={{ background: '#f97316' }} /> improved now</span>
        <span><i className="bar" style={{ background: '#2563eb' }} /> shortest-path tree</span>
      </div>
    </Stack>
  )
}
