import { useCallback, useEffect, useRef, useState } from 'react'
import { AlertCircle, ArrowUp, Clock, FileSearch, History, Info, Sparkles } from 'lucide-react'
import { api } from '../api'
import type { AskResponse } from '../types'
import PageHeader from '../components/PageHeader'
import ConfidenceMeter from '../components/ConfidenceMeter'
import SourceCard from '../components/SourceCard'
import DemoBanner from '../components/DemoBanner'

const SUGGESTIONS = [
  'What is the minimum attendance required to sit the end-term exam?',
  'How is SGPA calculated?',
  'What is the penalty for late assignment submission?',
  'How many credits are needed for the degree?',
  'What topics are covered in Machine Learning?',
  'How do I apply for re-evaluation?',
]

const STAGES = ['Searching documents', 'Ranking passages by meaning and keywords', 'Checking the answer against the sources']

export interface Prefill {
  text: string
  nonce: number
}

function AnswerText({ text, onCite }: { text: string; onCite: (n: number) => void }) {
  const inline = (line: string) =>
    line.split(/(\[\d+\])/g).map((part, i) => {
      const m = part.match(/^\[(\d+)\]$/)
      return m ? (
        <button key={i} className="cite" onClick={() => onCite(Number(m[1]))} aria-label={`Go to source ${m[1]}`}>
          {m[1]}
        </button>
      ) : (
        <span key={i}>{part}</span>
      )
    })
  const lines = text.split('\n').filter((l) => l.trim())
  return (
    <div className="answer-text">
      {lines.map((line, i) =>
        line.startsWith('- ') ? (
          <p key={i} className="answer-bullet">{inline(line.slice(2))}</p>
        ) : (
          <p key={i}>{inline(line)}</p>
        ),
      )}
    </div>
  )
}

export default function Assistant({ prefill }: { prefill: Prefill | null }) {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [stage, setStage] = useState(0)
  const [result, setResult] = useState<AskResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [history, setHistory] = useState<AskResponse[]>([])
  const [flash, setFlash] = useState<number | null>(null)
  const lastNonce = useRef<number | null>(null)

  useEffect(() => {
    if (!loading) return
    setStage(0)
    const t = window.setInterval(() => setStage((s) => Math.min(s + 1, STAGES.length - 1)), 900)
    return () => window.clearInterval(t)
  }, [loading])

  const submit = useCallback(async (q: string) => {
    const text = q.trim()
    if (text.length < 3 || loading) return
    setQuestion(text)
    setLoading(true)
    setError(null)
    try {
      const res = await api.ask(text)
      setResult(res)
      setHistory((h) => [res, ...h.filter((x) => x.question !== text)].slice(0, 8))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }, [loading])

  useEffect(() => {
    if (prefill && prefill.nonce !== lastNonce.current) {
      lastNonce.current = prefill.nonce
      void submit(prefill.text)
    }
  }, [prefill, submit])

  const jumpTo = (n: number) => {
    document.getElementById(`source-${n}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    setFlash(n)
    window.setTimeout(() => setFlash(null), 1600)
  }

  const refused = result && !result.supported

  return (
    <div className="page">
      <PageHeader title="AI Assistant" subtitle="Ask about rules, grading, attendance or the syllabus. Every answer shows the passage it came from." />
      <DemoBanner compact />

      <div className="assistant-grid">
        <div className="assistant-main">
          <form
            className="ask-box"
            onSubmit={(e) => {
              e.preventDefault()
              void submit(question)
            }}
          >
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  void submit(question)
                }
              }}
              placeholder="Type your question, for example: What happens if my attendance is below 65%?"
              rows={3}
              maxLength={1000}
              aria-label="Your question"
            />
            <div className="ask-foot">
              <span className="muted small">Enter to ask, Shift+Enter for a new line</span>
              <button className="btn btn-primary" type="submit" disabled={loading || question.trim().length < 3}>
                <Sparkles size={17} /> {loading ? 'Searching…' : 'Ask AI'}
              </button>
            </div>
          </form>

          <div className="chips" aria-label="Suggested questions">
            {SUGGESTIONS.map((s) => (
              <button key={s} className="chip chip-btn" onClick={() => void submit(s)} disabled={loading}>
                {s}
              </button>
            ))}
          </div>

          {loading && (
            <div className="card thinking" aria-live="polite">
              <div className="aurora-bar" />
              <ol>
                {STAGES.map((s, i) => (
                  <li key={s} className={i < stage ? 'done' : i === stage ? 'active' : ''}>
                    {s}
                  </li>
                ))}
              </ol>
            </div>
          )}

          {error && (
            <div className="notice" role="alert">
              <AlertCircle size={20} />
              <div>
                <strong>Could not get an answer</strong>
                <p>{error}</p>
              </div>
            </div>
          )}

          {result && !loading && (
            <>
              <section className={`card answer-card ${refused ? 'answer-refused' : 'answer-glow'}`} aria-live="polite">
                <div className="answer-top">
                  <span className={`badge ${refused ? 'badge-amber' : result.mode === 'llm' ? 'badge-lavender' : 'badge-teal'}`}>
                    {refused ? 'Not enough information' : result.mode === 'llm' ? 'AI answer from your documents' : 'Passages from your documents'}
                  </span>
                  <span className="muted small">
                    <Clock size={13} /> {(result.timing.total_ms / 1000).toFixed(2)} s
                  </span>
                </div>
                <h2 className="answer-question">{result.question}</h2>
                <AnswerText text={result.answer} onCite={jumpTo} />
                {result.mode === 'extractive' && (
                  <p className="hint">
                    <Info size={14} /> No LLM key is configured, so these are exact sentences from the sources. Add a key in{' '}
                    <code>backend/.env</code> for written answers.
                  </p>
                )}
                {result.llm_error && (
                  <p className="hint hint-warn">
                    <AlertCircle size={14} /> The LLM call failed, so extracted passages are shown instead.
                  </p>
                )}
                <ConfidenceMeter score={result.confidence.score} label={result.confidence.label} />
              </section>

              {result.sources.length > 0 && (
                <section>
                  <h2 className="section-title">
                    <FileSearch size={18} /> {refused ? 'Closest passages (not sufficient to answer)' : `Sources (${result.sources.length})`}
                  </h2>
                  <div className="sources">
                    {result.sources.map((s) => (
                      <SourceCard key={s.chunk_id} source={s} flash={flash === s.rank} />
                    ))}
                  </div>
                </section>
              )}
            </>
          )}

          {!result && !loading && !error && (
            <div className="card empty">
              <Sparkles size={28} />
              <h3>Ask your first question</h3>
              <p>Pick a suggestion above or type your own. If the documents do not contain the answer, the assistant will say so instead of guessing.</p>
            </div>
          )}
        </div>

        <aside className="assistant-side">
          <div className="card">
            <h3 className="side-title">
              <History size={17} /> Recent questions
            </h3>
            {history.length === 0 ? (
              <p className="muted small">Questions you ask in this session appear here.</p>
            ) : (
              <ul className="history">
                {history.map((h) => (
                  <li key={h.question}>
                    <button onClick={() => { setResult(h); setQuestion(h.question) }}>
                      <span className={`dot ${h.supported ? 'dot-on' : 'dot-amber'}`} />
                      {h.question}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
          <div className="card">
            <h3 className="side-title">How answers are built</h3>
            <ol className="how">
              <li>Your question is matched by meaning (FAISS) and by exact words (BM25).</li>
              <li>The best passages are combined and ranked.</li>
              <li>The answer is written only from those passages, and cites them.</li>
            </ol>
            <button className="link-btn" onClick={() => document.querySelector('textarea')?.focus()}>
              <ArrowUp size={14} /> Back to the question box
            </button>
          </div>
        </aside>
      </div>
    </div>
  )
}
