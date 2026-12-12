const RATING_COLORS = {
  Low: 'var(--low)',
  Moderate: 'var(--moderate)',
  Elevated: 'var(--elevated)',
  High: 'var(--high)',
}

export default function VerdictCard({ verdict, baseline, company }) {
  if (!verdict) return null

  const flip = baseline && baseline.rating !== verdict.rating

  return (
    <div className="verdict-section">
      <div className="phase-label">Risk Verdict — {company}</div>
      <div className="verdict-card">
        <div className="verdict-header">
          <div>
            <div className="verdict-title">Judge's Risk Rating</div>
            {verdict.decisive_evidence?.length > 0 && (
              <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
                Decisive evidence: {verdict.decisive_evidence.join(', ')}
              </div>
            )}
          </div>
          <span className={`rating-badge ${verdict.rating}`}>
            {verdict.rating}
          </span>
        </div>

        <div className="rationale">{verdict.rationale}</div>

        {baseline && (
          <div className="baseline-strip">
            <span className="label">Single-Agent Baseline:</span>
            <span
              className="baseline-rating"
              style={{
                color: RATING_COLORS[baseline.rating] ?? 'var(--text)',
                borderColor: RATING_COLORS[baseline.rating] ?? 'var(--border)',
              }}
            >
              {baseline.rating}
            </span>
            <span style={{ fontSize: 12, color: 'var(--text-muted)', flex: 1 }}>
              {baseline.rationale?.slice(0, 140)}…
            </span>
            {flip && (
              <span className="verdict-flip-tag">⚡ Verdict changed by debate</span>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
