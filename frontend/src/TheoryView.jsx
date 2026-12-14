import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { THEORY } from './theory'

// F8 main area: the algorithm's full write-up (idea, pseudocode, correctness, complexity).
export default function TheoryView({ state }) {
  const t = THEORY.find((x) => x.id === state.id)
  return (
    <article className="theory">
      <Markdown remarkPlugins={[remarkGfm]}>{t.markdown}</Markdown>
    </article>
  )
}
