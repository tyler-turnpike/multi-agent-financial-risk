import re
from langchain_core.runnables import RunnableConfig
from backend.graph.state import RiskAssessmentState, DebateTurn
from backend.llm.models import get_llm
from backend.config import settings
import backend.prompts.bear as prompt_mod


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
    turn = DebateTurn(round=round_num, agent="bear", argument=argument, cited_ids=cited_ids)

    await emit("debate_turn", {
        "round": round_num,
        "agent": "bear",
        "argument": argument,
        "cited_ids": cited_ids,
    })

    return {
        "debate_history": [turn],
        "debate_round": state["debate_round"] + 1,
    }


def _mock_argument(ticker: str, evidence: list, history: list, round_num: int) -> str:
    criticals = [e for e in evidence if e["severity"] == "critical"]
    warns = [e for e in evidence if e["severity"] == "warn"]

    risk_items = criticals + warns
    if not risk_items:
        risk_items = evidence

    risk_refs = " ".join(f"[{e['id']}]" for e in risk_items[:3])
    risk_stmts = "; ".join(e["statement"] for e in risk_items[:2])

    if round_num == 1:
        severity_word = "CRITICAL" if criticals else "significant"
        return (
            f"The evidence reveals {severity_word} risk factors that the Bull has glossed over. "
            f"Specifically, {risk_refs} show that: {risk_stmts}. "
            f"These are not minor concerns — they represent structural vulnerabilities "
            f"that could materially impair the company's financial position.\n\n"
            f"The Bull's focus on positive metrics ignores the tail risks embedded in "
            f"the evidence pool. A rigorous risk assessment must assign appropriate weight "
            f"to these {severity_word.lower()} signals."
        )
    else:
        return (
            f"Round {round_num}: The Bear case is reinforced, not weakened, by the Bull's rebuttal. "
            f"The risk signals {risk_refs} stand on their own merits: {risk_stmts}. "
            f"Pointing to strengths does not nullify documented weaknesses. "
            f"The Judge must weigh both sides — and the downside risks here are material."
        )


async def _llm_argument(ticker: str, evidence: list, history: list, round_num: int) -> str:
    llm = get_llm("bear")
    from langchain_core.messages import SystemMessage, HumanMessage
    response = await llm.ainvoke([
        SystemMessage(content=prompt_mod.SYSTEM),
        HumanMessage(content=prompt_mod.user_prompt(ticker, evidence, history, round_num)),
    ])
    return response.content


def _extract_ids(text: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"\[(Q\d+|QL\d+)\]", text)))
