// The theory pages are the same Markdown files as the report's notes (docs/algorithms/*.md),
// bundled at build time, so the website and the report always say the same thing.
const files = import.meta.glob('../../docs/algorithms/*.md', { query: '?raw', import: 'default', eager: true })

const doc = (name) => files[`../../docs/algorithms/${name}.md`] ?? `# Missing\n\nCould not find docs/algorithms/${name}.md.`

export const THEORY = [
  {
    id: 'dijkstra-heap',
    label: 'Dijkstra (heap)',
    markdown: doc('dijkstra-heap'),
    time: 'O((V + E) log V)',
    space: 'O(V + E)',
    use: 'The default choice whenever every weight is non-negative. Fastest in every one of our benchmarks, sparse or dense.',
    avoid: 'Any negative weight: its answer can be wrong, and it never notices.',
  },
  {
    id: 'dijkstra-array',
    label: 'Dijkstra (array)',
    markdown: doc('dijkstra-array'),
    time: 'O(V²)',
    space: 'O(V)',
    use: 'In theory, very dense graphs (E close to V²), where the heap’s extra log V per edge adds up. Simplest to implement.',
    avoid: 'Sparse graphs (its V² scan dominates) and negative weights. In our Python benchmarks it was never the fastest.',
  },
  {
    id: 'bellman-ford',
    label: 'Bellman–Ford',
    markdown: doc('bellman-ford'),
    time: 'O(V · E)',
    space: 'O(V)',
    use: 'Whenever negative weights may appear: the only one of the three that is correct then, and the only one that detects negative cycles.',
    avoid: 'Large graphs with only non-negative weights, and edge orders that force all V − 1 rounds.',
  },
]
