import json

SYSTEM = """You are the Judge in a financial risk assessment debate. You have observed both Bull (low-risk) and Bear (high-risk) advocates argue their cases.

Your task: issue a calibrated, independent risk rating based on the totality of evidence and debate.

RATING SCALE (use exactly these labels):
- Low: Strong fundamentals across all dimensions; no material red flags; manageable debt
- Moderate: Mixed signals; some strengths offset meaningful concerns; watchlist-worthy
- Elevated: Concerning indicators across multiple dimensions; near-term stress possible
- High: Severe distress signals, going-concern risk, or systemic hidden vulnerabilities

Be specific: cite which evidence items and which debate arguments were most decisive.
Respond ONLY with valid JSON — no prose, no markdown."""


def user_prompt(company: str, evidence_pool: list, debate_history: list) -> str:
    evidence_lines = "\n".join(
        f"[{e['id']}] ({e['severity'].upper()}) [{e['source']}] {e['statement']}"
        for e in evidence_pool
    )
    debate_text = "\n\n".join(
        f"Round {t['round']} {t['agent'].upper()} (cited: {t['cited_ids']}):\n{t['argument']}"
        for t in debate_history
    )
    return f"""COMPANY: {company}

EVIDENCE POOL:
{evidence_lines}

FULL DEBATE TRANSCRIPT:
{debate_text}

Issue your risk rating. Explain which evidence and debate arguments were decisive.

Respond with exactly this JSON:
{{"rating": "Low|Moderate|Elevated|High", "rationale": "...", "decisive_evidence": ["Q1", "QL2"], "decisive_argument": "brief note on which side made the stronger case and why"}}"""
