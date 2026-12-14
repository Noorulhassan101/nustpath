import { THEORY } from './theory'

// F8 sidebar: pick an algorithm; a short "when to use it" summary and links to see it in action.
export default function TheoryPanel({ state, setState, goTo }) {
  const t = THEORY.find((x) => x.id === state.id)
  return (
    <section>
      <div className="switch">
        {THEORY.map((x) => (
          <button key={x.id} type="button" className={x.id === state.id ? 'active' : ''} onClick={() => setState({ id: x.id })}>
            {x.label}
          </button>
        ))}
      </div>
      <table className="compare">
        <tbody>
          <tr>
            <td>Time</td>
            <td>{t.time}</td>
          </tr>
          <tr>
            <td>Extra space</td>
            <td>{t.space}</td>
          </tr>
        </tbody>
      </table>
      <div className="result">
        <h3>When to use it</h3>
        <p>{t.use}</p>
        <h3>When not to</h3>
        <p>{t.avoid}</p>
      </div>
      <div className="result">
        <h3>See it in action</h3>
        <button type="button" className="link" onClick={() => goTo('animate', t.id)}>
          ▶ Animate {t.label} on the campus
        </button>
        <br />
        <button type="button" className="link" onClick={() => goTo('benchmarks')}>
          📈 Benchmark results
        </button>
        {t.id === 'bellman-ford' && (
          <>
            <br />
            <button type="button" className="link" onClick={() => goTo('negative')}>
              ⚠ Negative weights demo
            </button>
          </>
        )}
      </div>
      <p className="muted small">The full write-up (right) is the same text as the project report's algorithm notes.</p>
    </section>
  )
}
