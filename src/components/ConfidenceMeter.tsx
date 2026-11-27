interface Props {
  score: number
  label: string
}

export default function ConfidenceMeter({ score, label }: Props) {
  const tone = label === 'High' ? 'high' : label === 'Medium' ? 'medium' : 'low'
  return (
    <div className="confidence" title="Based on embedding similarity and how many question terms the best passage covers">
      <div className="confidence-text">
        <span>Confidence</span>
        <strong>
          {score}% ({label})
        </strong>
      </div>
      <div className="meter" role="progressbar" aria-valuenow={score} aria-valuemin={0} aria-valuemax={100}>
        <div className={`meter-fill meter-${tone}`} style={{ width: `${Math.max(score, 3)}%` }} />
      </div>
    </div>
  )
}
