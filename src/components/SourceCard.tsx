import { useState } from 'react'
import { CheckCircle2, ChevronDown, ChevronUp, FileText } from 'lucide-react'
import type { Source } from '../types'

function ScoreBar({ label, value, max = 1 }: { label: string; value: number; max?: number }) {
  const pct = Math.min(100, Math.max(0, (value / max) * 100))
  return (
    <div className="score">
      <span>{label}</span>
      <div className="score-track">
        <div className="score-fill" style={{ width: `${pct}%` }} />
      </div>
      <b>{value.toFixed(2)}</b>
    </div>
  )
}

export default function SourceCard({ source, flash }: { source: Source; flash: boolean }) {
  const [open, setOpen] = useState(source.rank === 1)
  const long = source.text.length > 280
  return (
    <article id={`source-${source.rank}`} className={`source ${source.cited ? 'source-cited' : ''} ${flash ? 'source-flash' : ''}`}>
      <div className="source-head">
        <span className="source-rank">{source.rank}</span>
        <div className="source-title">
          <FileText size={16} />
          <strong>{source.document_name}</strong>
          <span className="chip">Page {source.page}</span>
          {source.cited && (
            <span className="chip chip-teal">
              <CheckCircle2 size={13} /> Used in answer
            </span>
          )}
        </div>
      </div>
      <p className={`source-text ${open || !long ? '' : 'source-text-clamp'}`}>{source.text}</p>
      {long && (
        <button className="link-btn" onClick={() => setOpen(!open)}>
          {open ? (
            <>
              Show less <ChevronUp size={14} />
            </>
          ) : (
            <>
              Show full passage <ChevronDown size={14} />
            </>
          )}
        </button>
      )}
      <div className="scores">
        <ScoreBar label="Semantic" value={source.semantic_score} />
        <ScoreBar label="Keyword (BM25)" value={source.bm25_score} max={Math.max(source.bm25_score, 8)} />
        <ScoreBar label="Hybrid" value={source.hybrid_score} />
      </div>
      <div className="source-id">Chunk {source.chunk_id}</div>
    </article>
  )
}
