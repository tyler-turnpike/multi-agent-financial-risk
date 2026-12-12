from langchain_core.runnables import RunnableConfig
from backend.graph.state import RiskAssessmentState
from backend.data_loader import load_financials
from backend.config import settings


async def run(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    emit = config["configurable"]["emit"]
    ticker = state["company"]

    await emit("status", {"phase": "gathering", "message": f"Loading data for {ticker}..."})

    financials = load_financials(ticker)

    return {
        "financials": financials,
        "debate_round": 0,
        "max_rounds": settings.max_debate_rounds,
        "converged": False,
        "evidence_pool": [],
        "quant_findings": {},
        "qualitative_findings": {},
        "final_rating": "",
        "rationale": "",
    }
