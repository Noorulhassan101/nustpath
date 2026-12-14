// What the map draws on the Negative weights tab: paid delivery legs, the two routes, or the cycle.
export function negativeHighlight(state) {
  const { info, mode, from, to, routeResult, cycleResult } = state
  if (!info) return {}
  const legStyle = { color: '#7c3aed', weight: 4, opacity: 0.9 }
  const legs = mode === 'delivery' ? info.delivery_legs : [...info.delivery_legs, info.cycle_leg]
  const arrows = legs.map((leg, i) => ({
    key: `leg-${i}`,
    from: leg.from,
    to: leg.to,
    style: legStyle,
    label: `Paid delivery ${leg.pickup} → ${leg.dropoff}: costs ${leg.cost.toFixed(2)} min (walk ${leg.walk_minutes.toFixed(2)})`,
  }))
  const lines = []
  if (mode === 'delivery' && routeResult) {
    if (routeResult.bellman_ford.path)
      lines.push({ key: 'bf', animate: true, positions: routeResult.bellman_ford.path, style: { color: '#16a34a', weight: 7, opacity: 0.85 }, label: 'Bellman–Ford (correct)' })
    if (routeResult.dijkstra.path)
      lines.push({ key: 'dj', animate: true, positions: routeResult.dijkstra.path, style: { color: '#ea580c', weight: 4, opacity: 1, dashArray: '8 6' }, label: 'Dijkstra (wrong)' })
  }
  if (mode === 'cycle' && cycleResult?.has_negative_cycle) {
    lines.push({ key: 'cycle', positions: cycleResult.cycle, style: { color: '#dc2626', weight: 8, opacity: 0.8 }, label: `Negative cycle: ${cycleResult.cycle_cost.toFixed(2)} min per lap` })
  }
  return { lines, arrows, selected: mode === 'delivery' ? [from, to].filter((x) => x !== null) : [info.cycle_source] }
}
