import { useCallback, useEffect, useState } from 'react'
import { ArrowRight, BookOpen, FileText, FolderOpen, MessageSquareText, Scale, Sparkles, Upload } from 'lucide-react'
import { api } from '../api'
import type { Analytics, PageId } from '../types'
import StatCard from '../components/StatCard'
import Notice from '../components/Notice'
import DemoBanner from '../components/DemoBanner'

interface Props {
  onNavigate: (page: PageId, question?: string) => void
}

const timeAgo = (iso: string) => {
  const mins = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60000))
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins} min ago`
  if (mins < 1440) return `${Math.round(mins / 60)} h ago`
  return `${Math.round(mins / 1440)} d ago`
}

export default function Overview({ onNavigate }: Props) {
  const [data, setData] = useState<Analytics | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [q, setQ] = useState('')

  const load = useCallback(() => {
    setError(null)
    api.analytics().then(setData).catch((e: Error) => setError(e.message))
  }, [])
  useEffect(load, [load])

  return (
    <div className="page">
      <section className="hero">
        <div className="hero-copy">
          <h1>Find the rule. Understand the answer. Trust the source.</h1>
          <p>
            Ask in plain language. AcademicAssist searches your regulations and syllabus, answers from what it finds, and
            shows the document and page behind every line.
          </p>
          <form
            className="hero-ask"
            onSubmit={(e) => {
              e.preventDefault()
              onNavigate('assistant', q.trim().length >= 3 ? q : undefined)
            }}
          >
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="What is the minimum attendance for exams?"
              aria-label="Ask a question"
            />
            <button className="btn btn-primary" type="submit">
              <Sparkles size={17} /> Ask AI
            </button>
          </form>
        </div>
      </section>

      <DemoBanner />
      {error && <Notice message={error} onRetry={load} />}

      <div className="grid-4">
        <StatCard icon={FileText} label="Indexed documents" value={data?.corpus.indexed_documents ?? '–'} hint={data ? `${data.corpus.total_chunks} searchable passages` : undefined} tone="teal" />
        <StatCard icon={BookOpen} label="Syllabus courses" value={data?.corpus.syllabus_courses ?? '–'} tone="lavender" />
        <StatCard icon={Scale} label="Regulations indexed" value={data?.corpus.regulations_indexed ?? '–'} tone="amber" />
        <StatCard icon={MessageSquareText} label="Questions answered" value={data?.usage.questions_answered ?? '–'} hint={data ? `${data.usage.questions_refused} declined for lack of evidence` : undefined} tone="navy" />
      </div>

      <div className="grid-2">
        <section className="card">
          <h2 className="card-title">Recent activity</h2>
          {!data || data.recent.length === 0 ? (
            <div className="empty-inline">
              <p className="muted">No questions yet. Ask the assistant something to see activity here.</p>
              <button className="btn btn-ghost" onClick={() => onNavigate('assistant')}>
                Open AI Assistant <ArrowRight size={16} />
              </button>
            </div>
          ) : (
            <ul className="activity">
              {data.recent.map((r, i) => (
                <li key={i}>
                  <span className={`dot ${r.supported ? 'dot-on' : 'dot-amber'}`} />
                  <button onClick={() => onNavigate('assistant', r.question)}>{r.question}</button>
                  <span className="muted small">
                    {r.supported ? `${r.confidence}% confidence` : 'declined'}, {timeAgo(r.ts)}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card">
          <h2 className="card-title">Quick access</h2>
          <div className="quick">
            <button onClick={() => onNavigate('assistant')}>
              <Sparkles size={20} />
              <span><strong>Ask the assistant</strong>Get a cited answer</span>
            </button>
            <button onClick={() => onNavigate('syllabus')}>
              <BookOpen size={20} />
              <span><strong>Browse the syllabus</strong>Units and topics per course</span>
            </button>
            <button onClick={() => onNavigate('regulations')}>
              <Scale size={20} />
              <span><strong>Read the regulations</strong>Key rules at a glance</span>
            </button>
            <button onClick={() => onNavigate('library')}>
              <Upload size={20} />
              <span><strong>Upload documents</strong>Add your own PDFs</span>
            </button>
            <button onClick={() => onNavigate('library')}>
              <FolderOpen size={20} />
              <span><strong>Manage the library</strong>Re-index or remove files</span>
            </button>
          </div>
        </section>
      </div>
    </div>
  )
}
