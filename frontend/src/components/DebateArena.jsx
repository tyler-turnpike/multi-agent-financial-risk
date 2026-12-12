export default function DebateArena({ turns, termination }) {
  const bull = turns.filter(t => t.agent === 'bull')
  const bear = turns.filter(t => t.agent === 'bear')
  const rounds = Math.max(
    bull.length ? bull[bull.length - 1].round : 0,
    bear.length ? bear[bear.length - 1].round : 0,
  )

  if (!turns.length) return (
    <div className="debate-section">
      <div className="phase-label">Debate Arena</div>
      <div style={{ color: 'var(--text-muted)', fontSize: 13, padding: '8px 0' }}>
        Debate will begin after evidence is gathered…
      </div>
    </div>
  )

  return (
    <div className="debate-section">
      <div className="phase-label">
        Debate Arena — {rounds} round{rounds !== 1 ? 's' : ''} • {turns.length} turns
      </div>

      {termination && (
        <div className="termination-notice">
          <span>⏹</span>
          <span>Debate ended: {termination}</span>
        </div>
      )}

      <div className="debate-arena">
        <div className="debate-col">
          <div className="col-header bull">🐂 Bull — Low Risk Case</div>
          {bull.map((t, i) => <TurnCard key={i} turn={t} />)}
        </div>
        <div className="debate-col">
          <div className="col-header bear">🐻 Bear — High Risk Case</div>
          {bear.map((t, i) => <TurnCard key={i} turn={t} />)}
        </div>
      </div>
    </div>
  )
}

function TurnCard({ turn }) {
  return (
    <div className={`turn-card ${turn.agent}`}>
      <div className="turn-meta">
        <span className="round-badge">Round {turn.round}</span>
        {turn.cited_ids?.length > 0 && (
          <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>
            citing {turn.cited_ids.length} evidence item{turn.cited_ids.length !== 1 ? 's' : ''}
          </span>
        )}
      </div>
      <div className="turn-argument">{turn.argument}</div>
      {turn.cited_ids?.length > 0 && (
        <div className="cited-ids">
          {turn.cited_ids.map(id => (
            <span key={id} className="cited-chip">{id}</span>
          ))}
        </div>
      )}
    </div>
  )
}
