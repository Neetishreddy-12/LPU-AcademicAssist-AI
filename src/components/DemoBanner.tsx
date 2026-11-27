import { FlaskConical } from 'lucide-react'

export default function DemoBanner({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`demo-banner ${compact ? 'demo-banner-compact' : ''}`} role="note">
      <FlaskConical size={18} />
      <span>
        <strong>Demonstration data.</strong> The built-in policies and syllabus are fictional samples. They are not
        official LPU rules. Upload real documents in the Document Library to use your own.
      </span>
    </div>
  )
}
