from backend.graph.state import RiskAssessmentState


def should_terminate(state: RiskAssessmentState) -> str:
    """Routing function for the conditional edge after bear_node."""
    if _max_rounds_reached(state):
        return "judge"
    if _staleness_detected(state):
        return "judge"
    if _convergence_detected(state):
        return "judge"
    return "bull"


def _max_rounds_reached(state: RiskAssessmentState) -> bool:
    return state["debate_round"] >= state["max_rounds"]


def _staleness_detected(state: RiskAssessmentState) -> bool:
    """Stop if the last round introduced no new cited evidence IDs."""
    history = state["debate_history"]
    if len(history) < 4:
        return False

    last_round = state["debate_round"]
    last_round_ids = set()
    for turn in history:
        if turn["round"] == last_round:
            last_round_ids.update(turn["cited_ids"])

    prev_round_ids = set()
    for turn in history:
        if turn["round"] == last_round - 1:
            prev_round_ids.update(turn["cited_ids"])

    return bool(prev_round_ids) and last_round_ids.issubset(prev_round_ids)


def _convergence_detected(state: RiskAssessmentState) -> bool:
    """Stop if both sides cite identical evidence sets (fully converged)."""
    history = state["debate_history"]
    if len(history) < 2:
        return False

    last_round = state["debate_round"]
    bull_ids = set()
    bear_ids = set()
    for turn in history:
        if turn["round"] == last_round:
            if turn["agent"] == "bull":
                bull_ids.update(turn["cited_ids"])
            elif turn["agent"] == "bear":
                bear_ids.update(turn["cited_ids"])

    return bool(bull_ids) and bool(bear_ids) and bull_ids == bear_ids
