import type { LucideIcon } from 'lucide-react'

interface Props {
  icon: LucideIcon
  label: string
  value: string | number
  hint?: string
  tone?: 'teal' | 'lavender' | 'amber' | 'navy'
}

export default function StatCard({ icon: Icon, label, value, hint, tone = 'teal' }: Props) {
  return (
    <div className="card stat-card">
      <span className={`stat-icon tone-${tone}`}>
        <Icon size={20} />
      </span>
      <div>
        <div className="stat-value">{value}</div>
        <div className="stat-label">{label}</div>
        {hint && <div className="stat-hint">{hint}</div>}
      </div>
    </div>
  )
}
