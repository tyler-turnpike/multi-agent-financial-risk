# Multi-Agent Financial Risk Assessment with Bull-Bear Debate — End-to-End Project Spec

A portfolio project that rebuilds a single-agent financial risk tool into a coordinated multi-agent system, where specialized agents gather evidence, argue opposing cases, and synthesize an explainable risk rating. Designed to demonstrate genuine multi-agent design — not a single agent with tools.

---

## 1. Project Overview

**Goal:** Given a company (financial statements, filings, recent news), produce an explainable risk rating through a team of agents that gather evidence, debate, and synthesize a verdict.

**The differentiator:** A structural Bull-vs-Bear debate. The risk assessment emerges from agents disagreeing, which is something a single agent structurally cannot replicate. The debate transcript *is* the explanation.

**Before/after story (your interview hook):** v1 was a single ReAct agent doing ratio analysis with hardcoded classification rules. v2 is a coordinated multi-agent system with separation of evidence-gathering, adversarial argumentation, and synthesis.

---

## 2. The Agent Team

| Agent | Role | Does NOT do |
|-------|------|-------------|
| **Orchestrator** | Decomposes the request, routes work, assembles final report | Make the risk judgment |
| **Quant agent** | Computes ratios (liquidity, solvency, profitability, leverage), flags anomalies | Decide overall risk |
| **Qualitative agent** | Reads filings/news for red flags (litigation, going-concern, tone) | Decide overall risk |
| **Bull agent** | Argues the strongest low-risk case from the gathered evidence | Gather new evidence |
| **Bear agent** | Argues the strongest high-risk case from the same evidence | Gather new evidence |
| **Judge / Synthesizer** | Weighs the debate, resolves disagreement, issues calibrated rating + rationale | Gather or argue |

**Design principle:** evidence-gatherers gather but don't decide; advocates argue but don't gather; the judge decides but does neither. This separation is the anti-bias mechanism and mirrors how real credit committees work.

---

## 3. Why Multi-Agent (defensible justification)

Keep these four answers rehearsed — interviewers press hardest here.

1. **Risk assessment is inherently adversarial.** A single agent anchors on one narrative and confirms it. Dedicated Bull/Bear advocates force both evidence directions to be represented.
2. **Tasks need different reasoning modes.** Quant ratio analysis vs qualitative filing interpretation are different jobs with different tools and failure modes; separating them lets each be optimized and debugged independently.
3. **Separation of evidence and judgment reduces bias.** No single step both finds and rules on its own evidence.
4. **Explainability is free.** The verdict emerges from a visible debate = built-in audit trail a CFO or regulator can read.

**The honest test:** the project only convinces if the multi-agent version produces *different, better* assessments than a single agent. Build a single-agent baseline and keep a case where the debate changed the verdict.

---

## 4. Architecture & Coordination Flow

```
                    ┌──────────────┐
   Company input →  │ Orchestrator │
                    └──────┬───────┘
                           │ (decompose + route)
              ┌────────────┴────────────┐
              ▼                         ▼
      ┌──────────────┐         ┌──────────────────┐
      │  Quant Agent │         │ Qualitative Agent│   ← run in parallel
      └──────┬───────┘         └────────┬─────────┘
             └────────────┬─────────────┘
                          ▼
                  ┌───────────────┐
                  │ Evidence Pool │  (shared state)
                  └───────┬───────┘
                          ▼
          ┌──────────────────────────────┐
          │   DEBATE LOOP (N rounds)      │
          │   Bull argues → Bear rebuts   │  ← termination conditions below
          └───────────────┬──────────────┘
                          ▼
                  ┌───────────────┐
                  │ Judge / Synth │ → Risk rating + rationale + transcript
                  └───────────────┘
```

**Framework choice:** LangGraph (you already have exposure). It models the routing, the parallel evidence step, and the debate loop as an explicit state graph — better for control flow and loops than CrewAI here. AutoGen is a viable alternative for the debate (it's conversation-native), but LangGraph gives you cleaner control over termination and state.

**Shared state object** (passed through the graph):
```python
class RiskAssessmentState(TypedDict):
    company: str
    quant_findings: dict          # ratios, anomalies, numeric flags
    qualitative_findings: dict     # red flags, tone, filing excerpts
    debate_history: list           # list of {round, agent, argument}
    debate_round: int
    final_rating: str              # e.g. Low / Moderate / Elevated / High
    rationale: str
```

---

## 5. The Debate Loop (the hard part — design it carefully)

This is where multi-agent projects succeed or fail. Three failure modes to engineer against:

| Failure mode | Fix |
|--------------|-----|
| Debate loops forever | Hard cap: max 3-4 rounds |
| Agents collapse into agreement ("you're right") | Strong role prompts: Bull *must* argue low-risk, Bear *must* argue high-risk, regardless of the other's points |
| Debate drifts off-topic | Constrain each turn to cite specific evidence from the pool |

**Termination conditions (stop when ANY is true):**
- Max rounds reached (e.g. 4).
- Judge detects convergence (both sides now agree on the key drivers).
- No new arguments introduced in a round (staleness check).

**Turn structure each round:**
1. Bull presents/extends its case, citing evidence IDs.
2. Bear rebuts and presents its case, citing evidence IDs.
3. State appends both to `debate_history`, increment `debate_round`.
4. Check termination → loop or exit to Judge.

**Prompt guardrail example (Bear agent):**
```
You are the Bear agent. Your role is to argue that this company carries
ELEVATED financial risk. You must build the strongest possible bearish case
using ONLY the evidence in the evidence pool — cite specific findings by ID.
Do not concede the overall verdict; that is the Judge's job. If the Bull
agent raises a strong point, rebut it or contextualize it, but maintain your
adversarial stance.
```

---

## 6. Tools Per Agent

| Agent | Tools |
|-------|-------|
| Quant | Financial-ratio calculator (Python funcs), anomaly flagger, statement parser |
| Qualitative | Filing/news retriever (RAG over 10-K/news), red-flag keyword + semantic scanner |
| Bull / Bear | Read-only access to evidence pool (no new tools — they reason over gathered evidence) |
| Judge | Rating rubric, calibration reference (rating scale definitions) |
| Orchestrator | Routing logic (which agents to call, in what order) |

> Note: Bull/Bear deliberately have NO retrieval tools. They argue over the *fixed* evidence set. This keeps the debate grounded and prevents each side from cherry-picking new data mid-argument.

---

## 7. Data & Scope

- **Input:** Start with 5-10 well-known public companies (mix of healthy + distressed — e.g. include a company that later had trouble, so the bear case has teeth).
- **Financials:** Pull from a free source (e.g. SEC EDGAR filings, or a static financials dataset). Keep statements as structured input.
- **Filings/news:** A handful of 10-K excerpts + recent headlines per company is enough for a demo.
- **Don't over-scope the data.** The project's value is the agent architecture, not data volume. 5 companies done well beats 500 done shallowly.

---

## 8. Repo Structure

```
multiagent-risk-assessment/
├── agents/
│   ├── orchestrator.py
│   ├── quant_agent.py
│   ├── qualitative_agent.py
│   ├── bull_agent.py
│   ├── bear_agent.py
│   └── judge_agent.py
├── graph/
│   ├── state.py              # RiskAssessmentState schema
│   ├── build_graph.py        # LangGraph wiring + edges + debate loop
│   └── termination.py        # debate stop conditions
├── tools/
│   ├── ratio_calculator.py
│   ├── filing_retriever.py
│   └── red_flag_scanner.py
├── data/
│   ├── financials/           # structured statements per company
│   └── filings/              # 10-K excerpts, news
├── baseline/
│   └── single_agent.py       # single-agent version for comparison
├── app/
│   └── streamlit_app.py      # input company → see debate + verdict live
├── examples/
│   └── debate_changed_verdict.md   # your money demo case
├── requirements.txt
└── README.md
```

**requirements.txt**
```
langgraph
langchain
langchain-openai
openai
chromadb
pandas
streamlit
python-dotenv
```

---

## 9. Streamlit Demo (make the coordination visible)

The demo's job is to make the multi-agent coordination *legible* — that's what lands.
- Input: pick or enter a company.
- Show evidence-gathering results (quant ratios + qualitative flags) in two panels.
- **Render the debate turn-by-turn** — Bull on one side, Bear on the other, round by round. This visual is the centerpiece.
- Show the Judge's final rating + rationale.
- Toggle: "Compare with single-agent baseline" → show how the verdicts differ.

---

## 10. Build Plan (≈ 2 focused weeks — this is harder than the churn project)

| Phase | Days | Deliverable |
|-------|------|-------------|
| 1. Scaffolding | 1-2 | Repo, state schema, LangGraph skeleton with stub agents passing state |
| 2. Evidence agents | 3-5 | Quant + Qualitative agents working with real tools on 1 company |
| 3. Debate loop | 6-9 | Bull/Bear agents + debate loop + termination logic (the hard part) |
| 4. Judge | 10-11 | Synthesizer producing calibrated rating + rationale |
| 5. Baseline + comparison | 12 | Single-agent baseline; find a case where debate changes the verdict |
| 6. Streamlit + README | 13-14 | Live debate UI, README with the comparison example embedded |

---

## 11. Concept Coverage (what this proves to an interviewer)

- [ ] Multi-agent orchestration (routing, hand-offs)
- [ ] Parallel agent execution (two evidence-gatherers)
- [ ] Adversarial / debate pattern between agents
- [ ] Shared state management across agents
- [ ] Loop control + termination conditions (non-trivial agent control flow)
- [ ] Role specialization + prompt engineering per role
- [ ] Separation of concerns (gather / argue / judge)
- [ ] RAG integration (qualitative agent over filings)
- [ ] Tool use scoped per agent
- [ ] Explainability via audit trail (debate transcript)
- [ ] Single-agent baseline comparison (proves the architecture earns its complexity)

---

## 12. Resume Bullets (fill brackets after building)

- Designed a multi-agent financial risk assessment system in LangGraph with 6 specialized agents (evidence, adversarial advocates, synthesizer) that produces explainable risk ratings via a structured Bull-vs-Bear debate.
- Engineered a bounded debate loop with termination conditions (max-rounds, convergence, staleness) and per-role prompt guardrails to prevent agent collapse and runaway loops.
- Built a single-agent baseline for comparison, demonstrating [N] cases where the multi-agent debate surfaced risks the single agent missed; deployed an interactive Streamlit app rendering the live debate and final verdict.

---

## Honest Caveats (keep these in mind while building)

1. **Don't over-engineer agent count.** If Orchestrator + Judge can merge, or the two gatherers can combine, do it. Deliberate minimalism beats agent sprawl.
2. **Token cost is real.** A 4-round debate with 6 agents burns tokens fast. Cap rounds, keep prompts tight, and consider a cheaper model for the gatherers and a stronger one for the Judge.
3. **The baseline comparison is non-optional.** Without it, you can't prove the multi-agent design earns its complexity — and that's the exact claim an interviewer will challenge.
