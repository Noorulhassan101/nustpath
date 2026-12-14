// Geometry for drawing a route at a steady pace along its real path.

// Metres between two [lat, lon] points (flat approximation, fine at campus scale).
export function metres(a, b) {
  const kx = 111320 * Math.cos((a[0] * Math.PI) / 180)
  return Math.hypot((b[1] - a[1]) * kx, (b[0] - a[0]) * 110574)
}

// The part of the route walked after `d` metres: whole segments, plus the exact point inside the current one.
export function walked(positions, cum, d) {
  if (d <= 0) return [positions[0], positions[0]]
  if (d >= cum[cum.length - 1]) return positions
  let i = 1
  while (cum[i] < d) i++
  const k = (d - cum[i - 1]) / (cum[i] - cum[i - 1] || 1)
  const [a, b] = [positions[i - 1], positions[i]]
  return [...positions.slice(0, i), [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]]
}
