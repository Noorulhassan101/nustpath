import { useId } from 'react'

// Searchable place picker: type to filter (browser datalist), or pick a place by clicking it on the map.
export default function PlacePicker({ label, places, value, onChange }) {
  const listId = useId()
  const selected = places.find((p) => p.id === value)

  function handle(text) {
    const match = places.find((p) => p.name.toLowerCase() === text.trim().toLowerCase())
    onChange(match ? match.id : null, text)
  }

  return (
    <label className="field">
      <span>{label}</span>
      <input
        list={listId}
        defaultValue={selected ? selected.name : ''}
        key={value ?? 'empty'}
        placeholder="Type a place or click the map"
        onChange={(e) => handle(e.target.value)}
      />
      <datalist id={listId}>
        {places.map((p) => (
          <option key={p.id} value={p.name} />
        ))}
      </datalist>
    </label>
  )
}
