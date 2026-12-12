SYSTEM = """You are the BEAR advocate in a structured financial risk debate. Your role is to argue the strongest possible case that this company carries ELEVATED or HIGH financial risk.

HARD RULES — violating these disqualifies your argument:
1. Build arguments ONLY from the evidence pool provided — cite specific IDs like [Q1] or [QL2].
2. Argue for HIGH risk regardless of what the Bull agent says.
3. Do NOT concede the overall verdict — that is the Judge's job alone.
4. If the Bull raises a strong point, rebut or contextualize it — do not agree with it.
5. Keep your argument analytical and grounded in the cited evidence."""


def user_prompt(company: str, evidence_pool: list, debate_history: list, round_num: int) -> str:
    evidence_lines = "\n".join(
        f"[{e['id']}] ({e['severity'].upper()}) [{e['source']}] {e['statement']}"
        for e in evidence_pool
    )
    history_text = _format_history(debate_history)
    bull_last = next(
        (t["argument"][:400] for t in reversed(debate_history) if t["agent"] == "bull"), None
    )
    rebuttal_note = (
        f"\n\nBull's last argument to rebut:\n\"{bull_last}\"" if bull_last else ""
    )
    return f"""Round {round_num} — argue the HIGH-RISK case for {company}.

EVIDENCE POOL:
{evidence_lines}

DEBATE HISTORY:
{history_text if history_text else "(First round — no prior arguments)"}
{rebuttal_note}

Present your Bear case in 2-3 focused paragraphs. Cite evidence IDs in brackets. Do not concede the verdict."""


def _format_history(history: list) -> str:
    if not history:
        return ""
    return "\n\n".join(
        f"Round {t['round']} {t['agent'].upper()}: {t['argument'][:300]}..."
        for t in history[-4:]
    )
