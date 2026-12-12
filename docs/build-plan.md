# Build Plan — Multi-Agent Financial Risk Assessment (Bull–Bear Debate)

Derived from `MultiAgent_Financial_Risk_Project_Spec.md`. Decisions locked in:

- **LLM provider:** OpenAI via `langchain-openai`.
- **Data:** curated static dataset committed to the repo (6 companies).
- **Frontend:** **React (Vite)** talking to a FastAPI backend over Server-Sent Events.
- **Scaffold location:** directly in the current folder (this folder is the repo root).
- **Timeline:** single-day sprint — built end-to-end in one session.

Divergence from the spec: frontend is **React (Vite)** streaming the debate live, not Streamlit.

> **Runs without an API key:** a `MOCK_LLM` mode (auto-on when `OPENAI_API_KEY` is unset) makes every agent return fast, deterministic canned output, so the full UI + SSE pipeline works end-to-end for free. Set `OPENAI_API_KEY` to switch to real agents.

---

## 1. Target Architecture

```
Company input
     │
     ▼
┌──────────────┐   deterministic routing (no LLM)
│ Orchestrator │   validate input, decompose, fan-out, assemble report
└──────┬───────┘
       ├───────────────┬───────────────┐
       ▼               ▼                │  ← Quant + Qualitative run in parallel
┌────────────┐  ┌──────────────────┐    │
│ Quant Agent│  │ Qualitative Agent│    │
│ (mini)     │  │ (mini + RAG)     │    │
└─────┬──────┘  └────────┬─────────┘    │
      └────────┬─────────┘              │
               ▼                        │
        ┌───────────────┐               │
        │ Evidence Pool │  ids: Q1..,QL1..  (shared state, frozen for debate)
        └───────┬───────┘               │
               ▼                        │
   ┌──────────────────────────────┐     │
   │  DEBATE LOOP (≤4 rounds)      │     │
   │  Bull (gpt-4o) → Bear (gpt-4o)│     │
   │  cite evidence IDs each turn  │     │
   │  terminate on: max-rounds /   │     │
   │  convergence / staleness      │     │
   └───────────────┬──────────────┘     │
                   ▼                     │
           ┌───────────────┐            │
           │ Judge (gpt-4o)│  rubric → calibrated rating + rationale
           └───────┬───────┘            │
                   ▼                     │
        Rating + rationale + full transcript ◄──── streamed to UI via SSE
```

**Key design principle (the anti-bias mechanism):** gatherers gather but don't decide; advocates argue but don't gather; the judge decides but does neither.

**Orchestrator = deterministic code, not an LLM.** Routing a fixed pipeline doesn't need a model — it's cheaper and more reliable, and it's a defensible interview point ("not everything in a multi-agent system needs to be an agent"). It still owns decompose → route → assemble.

---

## 2. Tech Stack

| Layer | Choice |
|-------|--------|
| Orchestration | LangGraph (explicit state graph: parallel fan-out + debate loop) |
| LLM | OpenAI via `langchain-openai` (+ deterministic mock mode) |
| RAG (qualitative) | ChromaDB with built-in `all-MiniLM-L6-v2` embeddings — **free, offline, no torch**; one-line swap to OpenAI `text-embedding-3-small` |
| Backend / API | FastAPI + `sse-starlette` (stream the debate as Server-Sent Events) |
| Frontend | **React (Vite)**; streams `/api/assess` via the Fetch streaming API; built to `frontend/dist` and served by FastAPI |
| Toolchain | Python 3.13 (venv) + Node LTS (user-space under `~/.local/node`) |
| Data | Static JSON (financials) + Markdown (filing excerpts/news) in `data/` |
| Tests | pytest |

**`requirements.txt`**
```
langgraph
langchain
langchain-openai
openai
chromadb
pandas
fastapi
uvicorn[standard]
sse-starlette
pydantic
python-dotenv
pytest
```

**Model assignment (per-agent, overridable in `.env`)** — cheap models gather, strong models argue/judge:

| Agent | Model | Why |
|-------|-------|-----|
| Orchestrator | — (none) | deterministic routing |
| Quant | `gpt-4o-mini` | mostly Python ratio math; LLM only summarizes/flags |
| Qualitative | `gpt-4o-mini` | extract red flags from retrieved excerpts |
| Bull | `gpt-4o` | needs genuine argumentation |
| Bear | `gpt-4o` | needs genuine argumentation |
| Judge | `gpt-4o` | calibrated synthesis (option: an o-series reasoning model) |

> Model IDs are env-driven, so the whole project can move to the `gpt-4.1` family (or any newer model) without code changes. `backend/llm/models.py` is the single swap point.

---

## 3. Repo Structure (scaffolded directly in this folder)

```
./  (repo root — "Financial Risk Analysis/")
├── backend/
│   ├── agents/
│   │   ├── orchestrator.py        # deterministic decompose/route/assemble
│   │   ├── quant_agent.py
│   │   ├── qualitative_agent.py
│   │   ├── bull_agent.py
│   │   ├── bear_agent.py
│   │   └── judge_agent.py
│   ├── graph/
│   │   ├── state.py               # RiskAssessmentState (TypedDict)
│   │   ├── build_graph.py         # LangGraph wiring, parallel + debate loop
│   │   └── termination.py         # max-rounds / convergence / staleness
│   ├── tools/
│   │   ├── ratio_calculator.py    # pure-Python financial ratios
│   │   ├── filing_retriever.py    # Chroma RAG over filing excerpts (lazy import)
│   │   └── red_flag_scanner.py    # keyword + semantic red-flag scan
│   ├── llm/
│   │   └── models.py              # per-agent OpenAI factory + mock LLM
│   ├── prompts/                   # role prompt templates (one per agent)
│   ├── baseline/
│   │   └── single_agent.py        # single-agent baseline for comparison
│   ├── api/
│   │   ├── main.py                # FastAPI app + SSE /api/assess
│   │   └── schemas.py             # pydantic request/event models
│   ├── data_loader.py             # load curated company financials + filings
│   └── config.py
├── frontend/                      # React (Vite)
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── api.js                 # SSE/stream client for /api/assess
│   │   ├── styles.css
│   │   └── components/
│   │       ├── CompanyBar.jsx
│   │       ├── EvidencePanel.jsx
│   │       ├── DebateArena.jsx
│   │       └── VerdictCard.jsx
│   └── dist/                      # built output, served by FastAPI
├── data/
│   ├── financials/                # <ticker>.json structured statements
│   └── filings/                   # <ticker>.md 10-K excerpts + news
├── scripts/
│   └── ingest_filings.py          # build the Chroma vector store from data/filings
├── examples/
│   └── debate_changed_verdict.md  # the money-demo case writeup
├── tests/
├── .env.example                   # OPENAI_API_KEY + model overrides
├── requirements.txt
├── run.sh                         # one-command: venv + deps + serve
├── README.md
├── PLAN.md
└── MultiAgent_Financial_Risk_Project_Spec.md
```

---

## 4. Shared State (LangGraph)

```python
# backend/graph/state.py
from typing import TypedDict, Literal

class Evidence(TypedDict):
    id: str                     # "Q1", "QL3" — citable handle
    source: Literal["quant", "qualitative"]
    statement: str
    severity: Literal["info", "warn", "critical"]

class DebateTurn(TypedDict):
    round: int
    agent: Literal["bull", "bear"]
    argument: str
    cited_ids: list[str]

class RiskAssessmentState(TypedDict):
    company: str
    quant_findings: dict
    qualitative_findings: dict
    evidence_pool: list[Evidence]   # frozen before debate starts
    debate_history: list[DebateTurn]
    debate_round: int
    max_rounds: int
    converged: bool
    final_rating: Literal["Low", "Moderate", "Elevated", "High"]
    rationale: str
```

Evidence IDs are the spine: gatherers mint them, advocates must cite them, the UI links debate chips back to the evidence panel.

---

## 5. The Debate Loop (the hard part)

LangGraph conditional edge loops `bull → bear → termination check → (loop | judge)`.

**Termination — stop when ANY is true:**
1. `debate_round >= max_rounds` (default 4).
2. **Convergence:** lightweight check that both sides now agree on the key drivers.
3. **Staleness:** a round introduces no new cited evidence IDs / no materially new argument.

**Guardrails against the three classic failure modes:**
- *Loops forever* → hard `max_rounds` cap.
- *Agents collapse into agreement* → strong role prompts; Bull MUST argue low-risk, Bear MUST argue high-risk; "do not concede the verdict — that's the Judge's job."
- *Drifts off-topic* → every turn cites specific evidence IDs from the frozen pool; Bull/Bear get **no retrieval tools**.

---

## 6. API + Streaming

`POST /api/assess` → SSE stream. Frontend renders each event as it arrives.

| Event | Payload |
|-------|---------|
| `status` | `{phase}` — gathering / debating / judging |
| `quant_findings` | ratios + flagged anomalies (+ evidence ids) |
| `qualitative_findings` | red flags + excerpts (+ evidence ids) |
| `debate_turn` | `{round, agent, argument, cited_ids}` |
| `termination` | `{reason}` |
| `verdict` | `{rating, rationale}` |
| `baseline` | `{rating, rationale}` — only when "compare" is on |
| `done` | — |

Other endpoints: `GET /api/companies`; `GET /` serves the built React app.

---

## 7. Frontend (React, the centerpiece)

React + Vite SPA:
- **CompanyBar:** company dropdown + "Run assessment" + "Compare with single-agent baseline" toggle.
- **EvidencePanel ×2** (Quant | Qualitative): fill in as gather events arrive; each finding shows its ID badge.
- **DebateArena:** two columns — Bull (calm/green) vs Bear (alert/red). Turn cards stream in round by round; cited evidence IDs are chips that highlight the matching finding.
- **VerdictCard:** rating badge (Low / Moderate / Elevated / High) + rationale + termination reason; baseline rating beside it when compare is on, flagged when they differ.

---

## 8. Curated Dataset (6 companies, healthy + distressed)

| Ticker | Profile | Role in demo |
|--------|---------|--------------|
| MSFT | Strong | clear Low-risk anchor |
| AAPL | Strong | Low-risk |
| JNJ | Strong, some litigation | qualitative red flags vs strong ratios |
| BA (Boeing) | Mixed | heavy qualitative red flags (litigation/safety) vs weak balance sheet |
| **SVB (2022)** | **Looks OK on ratios, hidden duration/liquidity + concentration risk** | **the money-demo case** |
| BBBY (2022) | Distressed, going-concern | High-risk, qualitative-driven |

Each company = `financials/<ticker>.json` + `filings/<ticker>.md`. Figures are illustrative-but-realistic (labelled as such). **SVB 2022** is the planned "debate changed the verdict" example.

---

## 9. Baseline + the Money Demo (non-optional)

`baseline/single_agent.py`: one agent with the same tools/data and rule-ish classification — the v1 story. Capture the case where the multi-agent debate produced a *different, better* verdict in `examples/debate_changed_verdict.md`.

---

## 10. Build Plan (single-day sprint)

Built directly in this folder in one session, in dependency order. Mock mode keeps every layer verifiable immediately without an API key.

| # | Step | Output |
|---|------|--------|
| 1 | Toolchain + plan | Node user-space, PLAN/memory updated |
| 2 | Backend core | config, OpenAI model factory (+mock), state, SSE schemas |
| 3 | Tools | ratio_calculator, red_flag_scanner, filing_retriever (RAG) |
| 4 | Agents + prompts | orchestrator, quant, qualitative, bull, bear, judge |
| 5 | Graph | LangGraph parallel fan-out + debate loop + termination + emitter |
| 6 | API | FastAPI SSE `/api/assess`, `/api/companies`, static serving |
| 7 | Data | 6 curated companies; SVB = money demo |
| 8 | Baseline | `single_agent.py` + comparison |
| 9 | Verify backend | venv, deps, run, stream end-to-end in mock mode |
| 10 | Frontend | Vite + React UI, stream client, build, serve |
| 11 | Docs | README + `examples/debate_changed_verdict.md` |

---

## 11. Concept Coverage (interview checklist)

- [ ] Multi-agent orchestration (routing, hand-offs)
- [ ] Parallel agent execution (two evidence-gatherers)
- [ ] Adversarial / debate pattern
- [ ] Shared state management
- [ ] Loop control + termination conditions
- [ ] Role specialization + per-role prompt engineering
- [ ] Separation of concerns (gather / argue / judge)
- [ ] RAG integration (qualitative agent over filings)
- [ ] Tool use scoped per agent
- [ ] Explainability via audit trail (debate transcript)
- [ ] Single-agent baseline comparison

---

## 12. Risks & Decisions Carried Forward

- **Token cost:** a 4-round debate burns tokens. Mitigation: `gpt-4o-mini` gatherers, hard round cap, tight prompts, `gpt-4o` Judge default, mock mode for UI work.
- **No OpenAI key in this build environment:** mock mode is what gets verified end-to-end here; real-agent output quality is the user's first run with a key.
- **Don't over-engineer agent count:** Orchestrator is deliberately deterministic; keep minimalism.
- **RAG is small on purpose:** a handful of excerpts per company.
```
