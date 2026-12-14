import { useEffect, useState } from 'react'

function App() {
  const [api, setApi] = useState('checking...')

  useEffect(() => {
    fetch('/api/health')
      .then((res) => (res.ok ? res.json() : Promise.reject(res.status)))
      .then((data) => setApi(data.status === 'ok' ? 'connected' : 'unexpected reply'))
      .catch(() => setApi('not reachable'))
  }, [])

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', maxWidth: 640, margin: '4rem auto', padding: '0 1rem' }}>
      <h1>nustpath</h1>
      <p>Shortest walking routes across NUST H-12, with Dijkstra (heap), Dijkstra (array) and Bellman–Ford.</p>
      <p>
        API status: <strong data-testid="api-status">{api}</strong>
      </p>
      <p style={{ color: '#666' }}>Placeholder page. Features coming soon.</p>
    </main>
  )
}

export default App
