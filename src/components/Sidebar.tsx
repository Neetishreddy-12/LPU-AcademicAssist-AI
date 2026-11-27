import { useEffect, useState } from 'react'
import { BarChart3, BookOpen, FolderOpen, GraduationCap, LayoutDashboard, Scale, Sparkles, X } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { api } from '../api'
import type { Health, PageId } from '../types'

const NAV: { id: PageId; label: string; icon: LucideIcon }[] = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'assistant', label: 'AI Assistant', icon: Sparkles },
  { id: 'syllabus', label: 'Syllabus Explorer', icon: BookOpen },
  { id: 'regulations', label: 'Academic Regulations', icon: Scale },
  { id: 'library', label: 'Document Library', icon: FolderOpen },
  { id: 'analytics', label: 'Analytics', icon: BarChart3 },
]

interface Props {
  page: PageId
  open: boolean
  onNavigate: (page: PageId) => void
  onClose: () => void
}

export default function Sidebar({ page, open, onNavigate, onClose }: Props) {
  const [health, setHealth] = useState<Health | null>(null)
  const [offline, setOffline] = useState(false)

  useEffect(() => {
    let alive = true
    const check = () =>
      api
        .health()
        .then((h) => alive && (setHealth(h), setOffline(false)))
        .catch(() => alive && setOffline(true))
    check()
    const timer = window.setInterval(check, 15000)
    return () => {
      alive = false
      window.clearInterval(timer)
    }
  }, [])

  return (
    <>
      <div className={`scrim ${open ? 'scrim-open' : ''}`} onClick={onClose} aria-hidden="true" />
      <aside className={`sidebar ${open ? 'sidebar-open' : ''}`} aria-label="Main navigation">
        <div className="brand">
          <span className="brand-mark">
            <GraduationCap size={22} />
          </span>
          <div>
            <div className="brand-name">LPU AcademicAssist</div>
            <div className="brand-sub">AI for academic rules</div>
          </div>
          <button className="icon-btn sidebar-close" onClick={onClose} aria-label="Close menu">
            <X size={20} />
          </button>
        </div>

        <nav className="nav">
          {NAV.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-item ${page === id ? 'nav-item-active' : ''}`}
              onClick={() => onNavigate(id)}
              aria-current={page === id ? 'page' : undefined}
            >
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-foot">
          <div className="status-card">
            <div className="status-row">
              <span className={`dot ${offline ? 'dot-off' : health ? 'dot-on' : 'dot-wait'}`} />
              <strong>{offline ? 'Backend offline' : health ? 'Backend connected' : 'Connecting…'}</strong>
            </div>
            {health && (
              <p>
                {health.documents} documents, {health.chunks} passages.{' '}
                {health.answer_mode === 'llm' ? 'AI-written answers.' : 'Extractive answers (no API key).'}
              </p>
            )}
            {offline && <p>Start the API on port 8000, then reload.</p>}
          </div>
          <p className="tagline">Find the Rule. Understand the Answer. Trust the Source.</p>
        </div>
      </aside>
    </>
  )
}
