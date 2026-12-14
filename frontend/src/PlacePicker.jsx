import { Select } from '@mantine/core'
import { IconMapPin } from '@tabler/icons-react'
import { useMemo } from 'react'

const GROUPS = {
  school: 'Schools',
  office: 'Offices',
  facility: 'Facilities',
  hostel: 'Hostels',
  food: 'Food',
  gate: 'Gates',
  sports: 'Sports',
  landmark: 'Landmarks',
}

// Searchable place picker, grouped by category. Places can also be picked by clicking them on the map.
export default function PlacePicker({ label, places, value, onChange, color = 'teal', clearable = false, placeholder }) {
  const data = useMemo(
    () =>
      Object.entries(GROUPS)
        .map(([cat, group]) => ({
          group,
          items: places
            .filter((p) => p.category === cat)
            .map((p) => ({ value: String(p.id), label: p.name }))
            .sort((a, b) => a.label.localeCompare(b.label)),
        }))
        .filter((g) => g.items.length),
    [places],
  )
  return (
    <Select
      label={label}
      data={data}
      value={value === null || value === undefined ? null : String(value)}
      onChange={(v) => onChange(v === null ? null : Number(v))}
      searchable
      clearable={clearable}
      nothingFoundMessage="No place with that name"
      placeholder={placeholder ?? 'Search or click the map'}
      leftSection={<IconMapPin size={18} color={`var(--mantine-color-${color}-6)`} />}
      maxDropdownHeight={320}
      comboboxProps={{ shadow: 'md', transitionProps: { transition: 'pop', duration: 150 } }}
    />
  )
}
