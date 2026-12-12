export default function CompanyBar({
  companies, selected, onSelect, compare, onCompare, onRun, isRunning, status
}) {
  return (
    <div className="control-bar">
      <select
        value={selected}
        onChange={e => onSelect(e.target.value)}
        disabled={isRunning}
      >
        <option value="">— Select a company —</option>
        {companies.map(c => (
          <option key={c.ticker} value={c.ticker}>
            {c.ticker} — {c.name}
          </option>
        ))}
      </select>

      <button
        className="btn btn-primary"
        disabled={!selected || isRunning}
        onClick={onRun}
      >
        {isRunning ? <><span className="spinner" />Analyzing…</> : 'Run Assessment'}
      </button>

      <label className="toggle-compare">
        <input type="checkbox" checked={compare} onChange={e => onCompare(e.target.checked)} />
        Compare with single-agent baseline
      </label>

      <span className={`status-chip ${status}`}>
        {status === 'idle' && 'Idle'}
        {status === 'running' && 'Running'}
        {status === 'done' && 'Done'}
        {status === 'error' && 'Error'}
      </span>
    </div>
  )
}
