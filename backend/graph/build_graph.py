import asyncio
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
from backend.graph.state import RiskAssessmentState
from backend.graph.termination import should_terminate
import backend.agents.orchestrator as orchestrator
import backend.agents.quant_agent as quant_agent
import backend.agents.qualitative_agent as qualitative_agent
import backend.agents.bull_agent as bull_agent
import backend.agents.bear_agent as bear_agent
import backend.agents.judge_agent as judge_agent


async def gather_node(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    """Run quant + qualitative evidence agents in parallel, then merge."""
    emit = config["configurable"]["emit"]
    await emit("status", {"phase": "gathering", "message": "Running evidence agents in parallel..."})

    quant_result, qual_result = await asyncio.gather(
        quant_agent.run(state, config),
        qualitative_agent.run(state, config),
    )

    quant_evidence = quant_result.pop("_quant_evidence", [])
    qual_evidence = qual_result.pop("_qual_evidence", [])
    evidence_pool = quant_evidence + qual_evidence

    await emit("quant_findings", {
        "evidence": [dict(e) for e in quant_evidence],
        "ratios": quant_result.get("quant_findings", {}).get("ratios", {}),
    })
    await emit("qualitative_findings", {
        "evidence": [dict(e) for e in qual_evidence],
    })

    return {
        **quant_result,
        **qual_result,
        "evidence_pool": evidence_pool,
    }


async def bull_node(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    await config["configurable"]["emit"](
        "status", {"phase": "debating", "message": f"Round {state['debate_round'] + 1} — Bull arguing..."}
    )
    return await bull_agent.run(state, config)


async def bear_node(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    await config["configurable"]["emit"](
        "status", {"phase": "debating", "message": f"Round {state['debate_round']} — Bear arguing..."}
    )
    result = await bear_agent.run(state, config)
    reason = _termination_reason(result.get("debate_round", state["debate_round"]), state)
    if reason:
        await config["configurable"]["emit"]("termination", {"reason": reason})
    return result


def _termination_reason(new_round: int, state: RiskAssessmentState) -> str | None:
    if new_round >= state["max_rounds"]:
        return f"Maximum debate rounds ({state['max_rounds']}) reached."
    return None


def build_graph():
    graph = StateGraph(RiskAssessmentState)

    graph.add_node("orchestrator", orchestrator.run)
    graph.add_node("gather", gather_node)
    graph.add_node("bull", bull_node)
    graph.add_node("bear", bear_node)
    graph.add_node("judge", judge_agent.run)

    graph.set_entry_point("orchestrator")
    graph.add_edge("orchestrator", "gather")
    graph.add_edge("gather", "bull")
    graph.add_edge("bull", "bear")
    graph.add_conditional_edges("bear", should_terminate, {"bull": "bull", "judge": "judge"})
    graph.add_edge("judge", END)

    return graph.compile()


# Module-level compiled graph (lazy so import doesn't fail without deps)
_app = None


def get_app():
    global _app
    if _app is None:
        _app = build_graph()
    return _app
