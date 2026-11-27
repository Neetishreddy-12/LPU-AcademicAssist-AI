import { useCallback, useState } from 'react'
import { Menu } from 'lucide-react'
import './App.css'
import type { PageId } from './types'
import Sidebar from './components/Sidebar'
import Overview from './pages/Overview'
import Assistant, { type Prefill } from './pages/Assistant'
import Syllabus from './pages/Syllabus'
import Regulations from './pages/Regulations'
import Library from './pages/Library'
import Analytics from './pages/Analytics'

export default function App() {
  const [page, setPage] = useState<PageId>('overview')
  const [menuOpen, setMenuOpen] = useState(false)
  const [prefill, setPrefill] = useState<Prefill | null>(null)

  const navigate = useCallback((next: PageId, question?: string) => {
    setPage(next)
    setMenuOpen(false)
    if (question) setPrefill({ text: question, nonce: Date.now() })
    window.scrollTo({ top: 0 })
  }, [])

  return (
    <div className="app">
      <Sidebar page={page} open={menuOpen} onNavigate={(p) => navigate(p)} onClose={() => setMenuOpen(false)} />
      <div className="main">
        <div className="topbar">
          <button className="icon-btn" onClick={() => setMenuOpen(true)} aria-label="Open menu">
            <Menu size={22} />
          </button>
          <strong>LPU AcademicAssist</strong>
        </div>
        {page === 'overview' && <Overview onNavigate={navigate} />}
        {/* The assistant stays mounted so its answer and history survive tab switches */}
        <div hidden={page !== 'assistant'}>
          <Assistant prefill={prefill} />
        </div>
        {page === 'syllabus' && <Syllabus onNavigate={navigate} />}
        {page === 'regulations' && <Regulations onNavigate={navigate} />}
        {page === 'library' && <Library />}
        {page === 'analytics' && <Analytics />}
      </div>
    </div>
  )
}
