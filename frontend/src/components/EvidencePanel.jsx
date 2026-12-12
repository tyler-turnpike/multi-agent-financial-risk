export default function EvidencePanel({ title, icon, evidence, ratios }) {
  if (!evidence.length && !ratios) return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-icon">{icon}</span> {title}
      </div>
      <div style={{ color: 'var(--text-muted)', fontSize: 13, padding: '8px 0' }}>
        Waiting for evidence…
      </div>
    </div>
  )

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-icon">{icon}</span> {title}
        <span style={{ marginLeft: 'auto', fontSize: 12, color: 'var(--text-muted)', fontWeight: 400 }}>
          {evidence.length} finding{evidence.length !== 1 ? 's' : ''}
        </span>
      </div>

      {ratios && Object.keys(ratios).length > 0 && (
        <details className="ratios-table">
          <summary>Key ratios</summary>
          <div className="ratio-grid">
            {Object.entries(ratios).map(([k, v]) => (
              <span key={k} className="ratio-pill">{k.replace(/_/g, ' ')}: {v}</span>
            ))}
          </div>
        </details>
      )}

      <div className="evidence-list" style={{ marginTop: ratios ? 12 : 0 }}>
        {evidence.map(e => (
          <div key={e.id} className={`evidence-item severity-${e.severity}`}>
            <span className="id-badge">{e.id}</span>
            <span className={`severity-dot ${e.severity}`} />
            <span className="statement">{e.statement}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
