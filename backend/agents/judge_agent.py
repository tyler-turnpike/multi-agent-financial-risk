from langchain_core.runnables import RunnableConfig
from backend.graph.state import RiskAssessmentState
from backend.llm.models import get_llm
from backend.config import settings
from backend.llm.utils import parse_llm_json
import backend.prompts.judge as prompt_mod


async def run(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    emit = config["configurable"]["emit"]
    ticker = state["company"]
    evidence_pool = state["evidence_pool"]
    debate_history = state["debate_history"]

    await emit("status", {"phase": "judging", "message": "Judge is weighing the debate..."})

    if settings.mock_llm:
        rating, rationale, decisive = _mock_verdict(ticker, evidence_pool, debate_history)
    else:
        rating, rationale, decisive = await _llm_verdict(ticker, evidence_pool, debate_history)

    await emit("verdict", {"rating": rating, "rationale": rationale, "decisive_evidence": decisive})

    return {"final_rating": rating, "rationale": rationale}


def _mock_verdict(ticker: str, evidence: list, debate_history: list) -> tuple[str, str, list]:
    critical_count = sum(1 for e in evidence if e["severity"] == "critical")
    warn_count = sum(1 for e in evidence if e["severity"] == "warn")
    score = critical_count * 3 + warn_count

    if score >= 6:
        rating = "High"
    elif score >= 4:
        rating = "Elevated"
    elif score >= 2:
        rating = "Moderate"
    else:
        rating = "Low"

    decisive_ids = [e["id"] for e in evidence if e["severity"] == "critical"][:3]
    if not decisive_ids:
        decisive_ids = [e["id"] for e in evidence if e["severity"] == "warn"][:2]

    critical_stmts = [e["statement"] for e in evidence if e["severity"] == "critical"]
    warn_stmts = [e["statement"] for e in evidence if e["severity"] == "warn"]

    if rating == "Low":
        rationale = (
            f"After reviewing both the Bull and Bear cases for {ticker}, the evidence pool "
            f"({len(evidence)} items) does not surface material risk factors. The positive indicators "
            f"dominate and the Bear failed to identify structural vulnerabilities. Risk rating: Low."
        )
    elif rating == "Moderate":
        rationale = (
            f"The debate revealed a mixed picture for {ticker}. The Bear correctly flagged "
            f"{warn_count} warning-level concern(s): {'; '.join(warn_stmts[:2])}. "
            f"However, these are offset by positive indicators. The company warrants monitoring. Risk rating: Moderate."
        )
    elif rating == "Elevated":
        rationale = (
            f"The Bear case prevailed on balance for {ticker}. Key risk drivers: "
            f"{'; '.join((critical_stmts + warn_stmts)[:3])}. "
            f"The Bull's rebuttals did not sufficiently address these structural concerns. Risk rating: Elevated."
        )
    else:
        rationale = (
            f"The Bear case was decisive for {ticker}. Critical risk signals: "
            f"{'; '.join(critical_stmts[:3])}. "
            f"These represent systemic vulnerabilities that the Bull could not rebut with the available evidence. "
            f"Risk rating: High."
        )

    return rating, rationale, decisive_ids


async def _llm_verdict(ticker: str, evidence: list, debate_history: list) -> tuple[str, str, list]:
    llm = get_llm("judge")
    from langchain_core.messages import SystemMessage, HumanMessage
    response = await llm.ainvoke([
        SystemMessage(content=prompt_mod.SYSTEM),
        HumanMessage(content=prompt_mod.user_prompt(ticker, evidence, debate_history)),
    ])
    parsed = parse_llm_json(response.content)
    return (
        parsed.get("rating", "Moderate"),
        parsed.get("rationale", ""),
        parsed.get("decisive_evidence", []),
    )
