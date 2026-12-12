import re
from langchain_core.runnables import RunnableConfig
from backend.graph.state import RiskAssessmentState, DebateTurn
from backend.llm.models import get_llm
from backend.config import settings
import backend.prompts.bull as prompt_mod


async def run(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    emit = config["configurable"]["emit"]
    ticker = state["company"]
    evidence_pool = state["evidence_pool"]
    debate_history = state["debate_history"]
    round_num = state["debate_round"] + 1

    if settings.mock_llm:
        argument = _mock_argument(ticker, evidence_pool, debate_history, round_num)
    else:
        argument = await _llm_argument(ticker, evidence_pool, debate_history, round_num)

    cited_ids = _extract_ids(argument)
    turn = DebateTurn(round=round_num, agent="bull", argument=argument, cited_ids=cited_ids)

    await emit("debate_turn", {
        "round": round_num,
        "agent": "bull",
        "argument": argument,
        "cited_ids": cited_ids,
    })

    return {"debate_history": [turn]}


def _mock_argument(ticker: str, evidence: list, history: list, round_num: int) -> str:
    positives = [e for e in evidence if e["severity"] == "info"]
    warns = [e for e in evidence if e["severity"] == "warn"]

    pos_refs = " ".join(f"[{e['id']}]" for e in positives[:3])
    pos_stmts = "; ".join(e["statement"] for e in positives[:2])

    if round_num == 1:
        return (
            f"The evidence strongly supports a LOW-RISK assessment for {ticker}. "
            f"The positive indicators {pos_refs} demonstrate that {pos_stmts}. "
            f"These fundamentals provide a solid foundation and should anchor the overall risk rating.\n\n"
            f"While the Bear may point to certain warning signals, these must be weighed against the "
            f"demonstrated financial strengths. The company's operating performance does not exhibit "
            f"the systemic vulnerabilities that would justify an elevated risk classification."
        )
    else:
        warn_rebuttal = ""
        if warns:
            warn_rebuttal = (
                f" The Bear's concerns about [{warns[0]['id']}] are noted, but this must be "
                f"contextualized within the broader positive picture painted by {pos_refs}."
            )
        return (
            f"Round {round_num}: I maintain my LOW-RISK position for {ticker}.{warn_rebuttal} "
            f"The fundamental metrics {pos_refs} remain the decisive factors here. "
            f"Risk assessments must be anchored in hard financial data, not speculative scenarios."
        )


async def _llm_argument(ticker: str, evidence: list, history: list, round_num: int) -> str:
    llm = get_llm("bull")
    from langchain_core.messages import SystemMessage, HumanMessage
    response = await llm.ainvoke([
        SystemMessage(content=prompt_mod.SYSTEM),
        HumanMessage(content=prompt_mod.user_prompt(ticker, evidence, history, round_num)),
    ])
    return response.content


def _extract_ids(text: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"\[(Q\d+|QL\d+)\]", text)))
