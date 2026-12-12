# Multi-Agent Financial Risk Assessment — Bull vs Bear

A portfolio project that demonstrates genuine multi-agent design: six specialized agents gather evidence, argue opposing cases, and synthesize an explainable risk rating through a structured Bull-vs-Bear debate.

## Why multi-agent?

A single agent anchors on one narrative and confirms it. Dedicated Bull/Bear advocates force both risk directions to be represented. The verdict emerges from a visible debate — the transcript *is* the explanation.

[**See the SVB demo →**](examples/debate_changed_verdict.md) — Single-agent says Moderate. Debate reveals the $15B HTM loss + 94% uninsured deposits → verdict flips to High.

---

## The Agent Team

| Agent | Role | Model |
|-------|------|-------|
| Orchestrator | Deterministic routing (no LLM) | — |
| Quant | Compute ratios, flag anomalies → evidence `Q*` | gpt-4o-mini |
| Qualitative | RAG over filings + red-flag scan → evidence `QL*` | gpt-4o-mini |
| Bull | Argue strongest LOW-risk case, cite evidence IDs | gpt-4o |
| Bear | Argue strongest HIGH-risk case, cite evidence IDs | gpt-4o |
| Judge | Weigh the debate, issue calibrated rating | gpt-4o |

## Architecture

```
Company input
     │
     ▼
Orchestrator (deterministic)
     │
     ├── Quant Agent ─────┐
     │                    ├── Evidence Pool (frozen)
     └── Qual Agent ──────┘
                          │
              ┌───────────▼──────────────┐
              │  Debate Loop (≤4 rounds)  │
              │  Bull → Bear → check     │
              └───────────┬──────────────┘
                          ▼
                     Judge → Rating + Rationale + Transcript
                          │
                          ▼ SSE stream → React UI
```

## Quick Start

```bash
# Clone / enter the repo
cd "Financial Risk Analysis"

# Copy env file and add your OpenAI key
cp .env.example .env
# Edit .env: set OPENAI_API_KEY=sk-...

# One-command launch (sets up venv, installs deps, builds frontend)
chmod +x run.sh && ./run.sh
```

Open **http://localhost:8000** — pick a company and run an assessment.

### Mock Mode (no API key needed)
If `OPENAI_API_KEY` is not set, the app automatically runs in **mock mode** — deterministic, fast, free. All agents return realistic canned output. The full UI, SSE stream, debate, and verdict all work.

```bash
# Force mock mode even with a key set
MOCK_LLM=1 ./run.sh
```

### Development Mode (hot reload)
```bash
# Terminal 1 — backend
source .venv/bin/activate && uvicorn backend.api.main:app --reload --port 8000

# Terminal 2 — frontend (proxies /api to :8000)
export PATH="$HOME/.local/node/bin:$PATH"
cd frontend && npm run dev    # → http://localhost:5173
```

### Build RAG Vector Store (real mode only)
```bash
source .venv/bin/activate && python scripts/ingest_filings.py
```

---

## Dataset

Six companies covering the full risk spectrum:

| Ticker | Profile | Expected Rating |
|--------|---------|----------------|
| MSFT | Strong — cloud growth, Aaa credit | Low |
| AAPL | Strong — high margin, massive FCF | Low |
| JNJ | Mixed — strong ratios, talc litigation overhang | Moderate |
| BA | Distressed — negative equity, FAA production cap | Elevated–High |
| **SVB (2022)** | **Hidden risk — good ratios, $15B HTM losses, 94% uninsured deposits** | **High (baseline: Moderate)** |
| BBBY (2022) | Distressed — going-concern, negative equity, cash burn | High |

Figures are **illustrative-but-realistic** (labelled in JSON). SVB figures are based on publicly reported FY2022 10-K data.

---

## Environment Variables

```env
OPENAI_API_KEY=sk-...        # omit → mock mode
MOCK_LLM=                    # 1 = force mock even with a key

MODEL_QUANT=gpt-4o-mini
MODEL_QUALITATIVE=gpt-4o-mini
MODEL_BULL=gpt-4o
MODEL_BEAR=gpt-4o
MODEL_JUDGE=gpt-4o           # upgrade to o-series for maximum reasoning

MAX_DEBATE_ROUNDS=4
```

---

## Concept Coverage (for interviews)

- Multi-agent orchestration with routing and hand-offs
- Parallel agent execution (Quant + Qualitative run concurrently)
- Adversarial debate pattern — Bull and Bear as structural adversaries
- Shared state management across a LangGraph StateGraph
- Loop control with three termination conditions (max-rounds, staleness, convergence)
- Role specialization + per-role prompt engineering with hard guardrails
- Separation of concerns: gather / argue / judge
- RAG integration via ChromaDB over 10-K filing excerpts
- Tool use scoped per agent (Bull/Bear have NO retrieval tools)
- Explainability via audit trail — the debate transcript is the rationale
- Single-agent baseline comparison proving the architecture earns its complexity

---

## Project Structure

```
backend/
  agents/          orchestrator, quant, qualitative, bull, bear, judge
  graph/           state.py, build_graph.py (LangGraph), termination.py
  tools/           ratio_calculator, red_flag_scanner, filing_retriever (RAG)
  llm/models.py    per-role OpenAI factory + mock mode
  baseline/        single_agent.py (the v1 comparison)
  api/main.py      FastAPI + SSE /api/assess
frontend/src/      React (Vite) — CompanyBar, EvidencePanel, DebateArena, VerdictCard
data/              financials/*.json + filings/*.md (6 companies)
examples/          debate_changed_verdict.md (SVB verdict flip writeup)
scripts/           ingest_filings.py (build Chroma store)
```
