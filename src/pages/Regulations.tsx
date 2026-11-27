import { useState } from 'react'
import { Sparkles } from 'lucide-react'
import type { PageId } from '../types'
import { regulationGroups } from '../data/regulations'
import PageHeader from '../components/PageHeader'
import DemoBanner from '../components/DemoBanner'

export default function Regulations({ onNavigate }: { onNavigate: (page: PageId, question?: string) => void }) {
  const [active, setActive] = useState(regulationGroups[0].id)
  const group = regulationGroups.find((g) => g.id === active) ?? regulationGroups[0]

  return (
    <div className="page">
      <PageHeader title="Academic Regulations" subtitle="Key rules at a glance. Select a rule to ask the assistant for the exact wording and source." />
      <DemoBanner />

      <div className="tabs" role="tablist">
        {regulationGroups.map((g) => (
          <button key={g.id} role="tab" aria-selected={g.id === active} className={`tab ${g.id === active ? 'tab-active' : ''}`} onClick={() => setActive(g.id)}>
            {g.label}
          </button>
        ))}
      </div>
      <p className="muted tab-intro">{group.intro}</p>

      <div className="rules">
        {group.rules.map((r) => (
          <article key={r.title} className="card rule">
            <div className="rule-top">
              <span className="rule-title">{r.title}</span>
              <span className="rule-value">{r.value}</span>
            </div>
            <p>{r.detail}</p>
            <div className="rule-foot">
              <span className="muted small">{r.source}</span>
              <button className="link-btn" onClick={() => onNavigate('assistant', r.ask)}>
                <Sparkles size={14} /> Ask AI
              </button>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
