# Multi-Agent Financial Risk Assessment: Bull vs Bear

![tests](https://github.com/tyler-turnpike/multi-agent-financial-risk/actions/workflows/tests.yml/badge.svg)
![python](https://img.shields.io/badge/python-3.11-blue) ![LangGraph](https://img.shields.io/badge/LangGraph-multi--agent-purple) ![license](https://img.shields.io/badge/license-MIT-green)

Six agents rate a company's financial risk. Two gather evidence, a **Bull** and a **Bear** argue opposite cases from that evidence, and a **Judge** issues the rating. The debate transcript is the explanation: every claim cites an evidence ID you can trace back to a ratio or a filing.

**Headline result** (GPT-4o run). On Silicon Valley Bank's FY2022 filings, a single-agent baseline rates SVB **Moderate**: profitable, with CET1 at 12.1%. The debate rates it **High**, because the Bear surfaces the **$15.2B of unrealised losses on held-to-maturity securities** (which the capital ratios don't show) and the **94% uninsured deposit base**. SVB failed on 10 March 2023. → [Full write-up](examples/debate_changed_verdict.md)

![SVB run: evidence, debate and verdict](docs/svb-demo.png)
<sub>UI running in mock mode (no API key). The layout and stream are real; the agent text is canned.</sub>

---

## Why multi-agent?

A single agent tends to anchor on the first numbers it sees and confirm them. Giving the high-risk and low-risk cases each a dedicated advocate forces both directions to be argued from the same frozen evidence. The Judge then weighs the arguments, not just the raw data. A single-agent baseline is built in (`backend/baseline/`), so every run can show whether the extra agents changed the answer.

## How it works

```
Company ──► Orchestrator (deterministic, no LLM)
               │
     ┌─────────┴─────────┐   run in parallel
  Quant agent       Qualitative agent
  ratios → Q1..Qn   RAG over 10-K excerpts + red-flag scan → QL1..QLn
     └─────────┬─────────┘
          Evidence pool (frozen)
               │
     Debate loop, ≤ 4 rounds:  Bull ─► Bear ─► stop?
               │                 (max rounds · staleness · convergence)
               ▼
            Judge ─► rating + rationale + decisive evidence IDs
               │
        FastAPI SSE stream ─► React UI (live debate, evidence panel, verdict)
```

| Agent | Job | Tools | Model |
|---|---|---|---|
| Orchestrator | Route the run | none | none |
| Quant | Compute ratios, flag anomalies | `ratio_calculator` | gpt-4o-mini |
| Qualitative | Retrieve filing passages, scan for red flags | `filing_retriever` (ChromaDB), `red_flag_scanner` | gpt-4o-mini |
| Bull | Strongest **low-risk** case, citing evidence IDs | none: argues only from the pool | gpt-4o |
| Bear | Strongest **high-risk** case, citing evidence IDs | none: argues only from the pool | gpt-4o |
| Judge | Weigh the debate, issue a calibrated rating | none | gpt-4o |

Bull and Bear get no retrieval tools on purpose. They can only argue from evidence the gatherers found, so they can't invent facts mid-debate.

## Run it

```bash
git clone https://github.com/tyler-turnpike/multi-agent-financial-risk.git
cd multi-agent-financial-risk
cp .env.example .env          # add OPENAI_API_KEY, or leave it empty for mock mode
./run.sh                      # venv + deps + frontend build + server
```

Open http://localhost:8000, pick a company and tick **Compare with single-agent baseline**.

**Mock mode.** Without an API key, every agent returns deterministic canned output and the Judge becomes a simple severity-weighted score. Mock mode is for running the UI and the tests for free. It is not how ratings are produced. Real ratings come from the LLM agents.

Dev mode with hot reload:

```bash
source .venv/bin/activate && uvicorn backend.api.main:app --reload --port 8000
cd frontend && npm install && npm run dev      # http://localhost:5173, proxies /api
```

To build the RAG store (real mode): `python scripts/ingest_filings.py`

## Tests

```bash
MOCK_LLM=1 python -m pytest -q
```

The tests cover the red-flag scanner (whole-word matching, negation handling: "*no* going-concern language" is a clean signal, not a red flag) and an end-to-end mock run of the LangGraph pipeline over the SSE stream. CI runs them on every push.

## Dataset

Six companies spanning the risk spectrum: MSFT, AAPL (strong); JNJ (litigation overhang); BA (distressed); **SVB 2022** (hidden risk); BBBY 2022 (going-concern). Each has a `financials/*.json` and a `filings/*.md` of 10-K excerpts and headlines. The figures are illustrative but realistic and labelled as such in the JSON. SVB's figures follow its reported FY2022 10-K.

## Project layout

```
backend/
  agents/      orchestrator, quant, qualitative, bull, bear, judge
  graph/       LangGraph StateGraph, shared state, termination rules
  tools/       ratio_calculator, red_flag_scanner, filing_retriever (RAG)
  llm/         per-role model factory + mock mode
  baseline/    single-agent comparison
  api/         FastAPI + SSE endpoint /api/assess
frontend/src/  React (Vite): CompanyBar, EvidencePanel, DebateArena, VerdictCard
data/          financials/*.json, filings/*.md
examples/      SVB write-up
docs/          spec, build plan, screenshot
tests/         scanner + pipeline tests
```

## Limitations and next steps

- The filings are hand-curated excerpts, not full 10-Ks. Next: pull them from SEC EDGAR automatically.
- Ratings are judged on 6 companies. A proper evaluation needs a labelled set (e.g. past bank failures vs survivors) and a calibration check.
- The red-flag scanner is keyword-based with negation handling. An LLM or classifier pass would catch paraphrased risks.

---

Built by **Aryan Singh Rathore** (BS-MS Economics, IIT Roorkee) · [GitHub](https://github.com/tyler-turnpike)
