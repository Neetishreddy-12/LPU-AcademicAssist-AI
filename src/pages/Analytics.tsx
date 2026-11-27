import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Activity, Gauge, MessageSquareText, ShieldCheck, Timer, Target } from 'lucide-react'
import { api } from '../api'
import type { Analytics as AnalyticsData } from '../types'
import PageHeader from '../components/PageHeader'
import StatCard from '../components/StatCard'
import Notice from '../components/Notice'

const TEAL = '#19C7B5'
const LAVENDER = '#A78BFA'
const AMBER = '#F4B860'
const NAVY = '#172554'
const PIE_COLORS: Record<string, string> = { High: TEAL, Medium: LAVENDER, Low: AMBER, Refused: '#94A3B8' }

function ChartCard({ title, note, children, empty }: { title: string; note?: string; children: ReactNode; empty: boolean }) {
  return (
    <section className="card chart-card">
      <h2 className="card-title">{title}</h2>
      {note && <p className="muted small">{note}</p>}
      {empty ? <div className="chart-empty muted">Ask a few questions to see this chart.</div> : <div className="chart-box">{children}</div>}
    </section>
  )
}

export default function Analytics() {
  const [data, setData] = useState<AnalyticsData | null>(null)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(() => {
    setError(null)
    api.analytics().then(setData).catch((e: Error) => setError(e.message))
  }, [])
  useEffect(load, [load])

  const none = !data || data.usage.questions_asked === 0
  const tooltipStyle = { borderRadius: 12, border: '1px solid #E3E8F2', boxShadow: '0 8px 24px rgba(16,23,42,.12)' }

  return (
    <div className="page">
      <PageHeader title="Analytics" subtitle="How the assistant is being used and how well retrieval is performing." />
      {error && <Notice message={error} onRetry={load} />}

      <div className="grid-4">
        <StatCard icon={MessageSquareText} label="Questions asked" value={data?.usage.questions_asked ?? '–'} hint={data ? `${data.usage.questions_answered} answered` : undefined} tone="teal" />
        <StatCard icon={Gauge} label="Average confidence" value={data ? `${data.usage.avg_confidence}%` : '–'} hint="Across answered questions" tone="lavender" />
        <StatCard icon={ShieldCheck} label="Declined rate" value={data ? `${data.usage.refusal_rate}%` : '–'} hint="Not enough evidence in the documents" tone="amber" />
        <StatCard icon={Timer} label="Avg retrieval time" value={data ? `${data.retrieval.avg_retrieval_ms} ms` : '–'} hint={data ? `${(data.retrieval.avg_total_ms / 1000).toFixed(2)} s end to end` : undefined} tone="navy" />
      </div>

      <div className="grid-2">
        <ChartCard title="Questions per day" note="Last 7 days" empty={none}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data?.questions_by_day} margin={{ left: -20, right: 8, top: 8 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E3E8F2" />
              <XAxis dataKey="date" tickLine={false} axisLine={false} fontSize={12} />
              <YAxis allowDecimals={false} tickLine={false} axisLine={false} fontSize={12} />
              <Tooltip contentStyle={tooltipStyle} />
              <Bar dataKey="questions" fill={TEAL} radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Answer confidence" note="How answers were graded" empty={none}>
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={data?.confidence_distribution.filter((d) => d.value > 0)} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} paddingAngle={3}>
                {data?.confidence_distribution.filter((d) => d.value > 0).map((d) => <Cell key={d.name} fill={PIE_COLORS[d.name]} />)}
              </Pie>
              <Tooltip contentStyle={tooltipStyle} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Document usage" note="Times a document was cited in an answer" empty={!data || data.document_usage.length === 0}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data?.document_usage} layout="vertical" margin={{ left: 10, right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E3E8F2" />
              <XAxis type="number" allowDecimals={false} tickLine={false} axisLine={false} fontSize={12} />
              <YAxis type="category" dataKey="name" width={150} tickLine={false} axisLine={false} fontSize={11} tickFormatter={(v: string) => v.replace('_DEMO.pdf', '').replace(/_/g, ' ')} />
              <Tooltip contentStyle={tooltipStyle} />
              <Bar dataKey="count" fill={LAVENDER} radius={[0, 8, 8, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Search performance" note="Milliseconds per question, latest 20" empty={none}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data?.latency} margin={{ left: -10, right: 8, top: 8 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E3E8F2" />
              <XAxis dataKey="n" tickLine={false} axisLine={false} fontSize={12} />
              <YAxis tickLine={false} axisLine={false} fontSize={12} />
              <Tooltip contentStyle={tooltipStyle} />
              <Legend />
              <Line type="monotone" dataKey="retrieval_ms" name="Retrieval" stroke={TEAL} strokeWidth={2.5} dot={false} />
              <Line type="monotone" dataKey="total_ms" name="Total" stroke={NAVY} strokeWidth={2.5} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      <div className="grid-2">
        <section className="card">
          <h2 className="card-title"><Target size={18} /> Retrieval statistics</h2>
          <dl className="kv">
            <div><dt>Average top hybrid score</dt><dd>{data?.retrieval.avg_top_hybrid_score ?? '–'}</dd></div>
            <div><dt>Passages retrieved per question</dt><dd>{data?.retrieval.avg_sources ?? '–'}</dd></div>
            <div><dt>Indexed passages</dt><dd>{data?.corpus.total_chunks ?? '–'}</dd></div>
            <div><dt>Written by LLM</dt><dd>{data?.retrieval.modes.llm ?? 0}</dd></div>
            <div><dt>Extracted passages</dt><dd>{data?.retrieval.modes.extractive ?? 0}</dd></div>
            <div><dt>Declined</dt><dd>{data?.retrieval.modes.refusal ?? 0}</dd></div>
          </dl>
        </section>
        <section className="card">
          <h2 className="card-title"><Activity size={18} /> System</h2>
          <dl className="kv">
            <div><dt>Embedding model</dt><dd>{data?.system.embedding_backend ?? '–'}</dd></div>
            <div><dt>Vector search</dt><dd>{data ? (data.system.faiss ? 'FAISS' : 'NumPy fallback') : '–'}</dd></div>
            <div><dt>Answer engine</dt><dd>{data ? (data.system.llm_provider === 'none' ? 'Extractive fallback' : data.system.llm_provider) : '–'}</dd></div>
            <div><dt>Chunk size / overlap</dt><dd>{data ? `${data.system.chunk_size} / ${data.system.chunk_overlap} words` : '–'}</dd></div>
          </dl>
        </section>
      </div>
    </div>
  )
}
