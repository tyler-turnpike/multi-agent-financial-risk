import { useState, useEffect, useCallback } from 'react'
import CompanyBar from './components/CompanyBar'
import EvidencePanel from './components/EvidencePanel'
import DebateArena from './components/DebateArena'
import VerdictCard from './components/VerdictCard'
import { streamAssessment, fetchCompanies } from './api'

export default function App() {
  const [companies, setCompanies] = useState([])
  const [selected, setSelected] = useState('')
  const [compare, setCompare] = useState(false)
  const [status, setStatus] = useState('idle')     // idle | running | done | error
  const [phase, setPhase] = useState('')
  const [mockMode, setMockMode] = useState(false)

  const [quantEvidence, setQuantEvidence] = useState([])
  const [qualEvidence, setQualEvidence] = useState([])
  const [ratios, setRatios] = useState({})
  const [turns, setTurns] = useState([])
  const [termination, setTermination] = useState('')
  const [verdict, setVerdict] = useState(null)
  const [baseline, setBaseline] = useState(null)

  useEffect(() => {
    fetchCompanies().then(data => {
      setCompanies(data)
    })
    fetch('/api/health').then(r => r.json()).then(d => setMockMode(d.mock_mode)).catch(() => {})
  }, [])

  const reset = () => {
    setQuantEvidence([])
    setQualEvidence([])
    setRatios({})
    setTurns([])
    setTermination('')
    setVerdict(null)
    setBaseline(null)
    setPhase('')
  }

  const runAssessment = useCallback(async () => {
    if (!selected) return
    reset()
    setStatus('running')

    try {
      for await (const event of streamAssessment(selected, compare)) {
        switch (event.type) {
          case 'status':
            setPhase(event.data?.message ?? event.data?.phase ?? '')
            break
          case 'quant_findings':
            setQuantEvidence(event.data?.evidence ?? [])
            setRatios(event.data?.ratios ?? {})
            break
          case 'qualitative_findings':
            setQualEvidence(event.data?.evidence ?? [])
            break
          case 'debate_turn':
            setTurns(prev => [...prev, event.data])
            break
          case 'termination':
            setTermination(event.data?.reason ?? '')
            break
          case 'verdict':
            setVerdict(event.data)
            break
          case 'baseline':
            setBaseline(event.data)
            break
          case 'done':
            setStatus('done')
            break
          case 'error':
            setStatus('error')
            setPhase(event.data?.message ?? 'Unknown error')
            break
        }
      }
    } catch (err) {
      setStatus('error')
      setPhase(err.message)
    }
  }, [selected, compare])

  const companyName = companies.find(c => c.ticker === selected)?.name ?? selected

  return (
    <div className="app">
      {mockMode && (
        <div className="mock-banner">
          ⚡ Running in <strong>Mock Mode</strong> — set OPENAI_API_KEY in .env to use real agents
        </div>
      )}

      <header>
        <h1>Financial Risk Assessment</h1>
        <span className="badge">Multi-Agent • Bull vs Bear</span>
        {phase && status === 'running' && (
          <span style={{ fontSize: 12, color: 'var(--text-muted)', marginLeft: 'auto' }}>
            <span className="spinner" />{phase}
          </span>
        )}
      </header>

      <div className="main">
        <CompanyBar
          companies={companies}
          selected={selected}
          onSelect={setSelected}
          compare={compare}
          onCompare={setCompare}
          onRun={runAssessment}
          isRunning={status === 'running'}
          status={status}
        />

        {/* Evidence gathering */}
        {(quantEvidence.length > 0 || qualEvidence.length > 0 || status === 'running') && (
          <>
            <div className="phase-label">Evidence Gathering — Quant & Qualitative agents run in parallel</div>
            <div className="evidence-row">
              <EvidencePanel
                title="Quantitative Analysis"
                icon="📊"
                evidence={quantEvidence}
                ratios={ratios}
              />
              <EvidencePanel
                title="Qualitative Analysis"
                icon="📄"
                evidence={qualEvidence}
                ratios={null}
              />
            </div>
          </>
        )}

        {/* Debate arena */}
        {(turns.length > 0 || (status === 'running' && quantEvidence.length > 0)) && (
          <DebateArena turns={turns} termination={termination} />
        )}

        {/* Verdict */}
        {verdict && (
          <VerdictCard verdict={verdict} baseline={baseline} company={companyName} />
        )}

        {/* Idle empty state */}
        {status === 'idle' && (
          <div className="empty-state">
            <div style={{ fontSize: 40, marginBottom: 16 }}>⚖️</div>
            <div style={{ fontWeight: 600, marginBottom: 8 }}>Select a company and run an assessment</div>
            <div>
              Six specialized agents will gather evidence, debate the risk, and issue an explainable rating.
            </div>
            <div style={{ marginTop: 8, color: 'var(--text-muted)', fontSize: 12 }}>
              Try <strong>SVB (2022)</strong> with baseline comparison to see the verdict flip.
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
