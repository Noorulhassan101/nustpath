import { Component } from 'react'

// If a panel crashes while drawing, show a message in its place instead of blanking the whole page.
// Give it key={tab} so switching tabs starts fresh.
export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { error: null }
  }

  static getDerivedStateFromError(error) {
    return { error }
  }

  render() {
    if (this.state.error) {
      return (
        <div className="crash">
          <p className="error">Something went wrong while showing this part of the page.</p>
          <p className="muted small">{String(this.state.error.message || this.state.error)}</p>
          <button type="button" onClick={() => this.setState({ error: null })}>
            Try again
          </button>
        </div>
      )
    }
    return this.props.children
  }
}
