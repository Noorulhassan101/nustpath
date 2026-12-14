// Replays an algorithm's recorded trace (from the Python API) up to a given step.
// This only applies the changes Python recorded; it never runs or recomputes the algorithm.

export function stateAt(anim, step) {
  const n = anim.places.length
  const dist = new Array(n).fill(null)
  const pred = new Array(n).fill(null)
  const settled = new Set()
  dist[anim.source] = 0
  for (let i = 0; i < step; i++) {
    const s = anim.steps[i]
    if (s.settled !== undefined) settled.add(s.settled)
    for (const [v, d, p] of s.changes) {
      dist[v] = d
      pred[v] = p
    }
  }
  const current = step > 0 ? anim.steps[step - 1] : null
  return { dist, pred, settled, current }
}

const fmt = (d) => `${d.toFixed(1)} min`

// One sentence describing what happened in the current step.
export function describe(anim, step) {
  if (step === 0) {
    return `Start: ${anim.places[anim.source].name} has distance 0; every other place is ∞ (not reached yet).`
  }
  const s = anim.steps[step - 1]
  const name = (v) => anim.places[v].name
  const improved = s.changes.map(([v, d]) => `${name(v)} (${fmt(d)})`)
  const list = improved.length ? `Improved: ${improved.join(', ')}.` : 'No distance improved.'
  if (s.settled !== undefined) {
    const { dist } = stateAt(anim, step - 1)
    return `Step ${step}: settled ${name(s.settled)} at ${fmt(dist[s.settled] ?? 0)}, the closest place not yet settled. ${list}`
  }
  if (s.detection) {
    return s.negative_cycle
      ? `Detection round: an edge can still be relaxed, so a negative cycle exists.`
      : `Detection round: no edge can be relaxed any more, so there is no negative cycle.`
  }
  if (!s.changes.length) {
    return `Round ${s.round}: relaxed every edge; nothing changed, so the distances are final and Bellman–Ford stops early.`
  }
  return `Round ${s.round}: relaxed every edge in turn. ${list}`
}
