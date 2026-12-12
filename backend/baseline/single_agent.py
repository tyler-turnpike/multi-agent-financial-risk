"""
Single-agent baseline — v1 of the risk assessment tool.

A single ReAct-style agent that computes financial ratios and applies simple
rule-based classification. It has NO qualitative analysis, NO debate, and NO
adversarial review. This is the baseline the multi-agent system is compared against.

The SVB case is where this baseline fails: surface ratios look OK (profitable,
adequate capital ratios) → baseline says "Moderate". The multi-agent system's
qualitative agent catches the HTM unrealized losses and deposit concentration,
leading the Bear to win the debate → final rating "High".
"""
import json
from backend.data_loader import load_financials
from backend.tools.ratio_calculator import compute_ratios, flag_ratio_anomalies
from backend.config import settings


RULE_BASED_LOGIC = """
Classification rules (applied in order, first match wins):
1. current_ratio < 1.0                    → High
2. interest_coverage < 1.5 OR < 0         → High
3. debt_to_equity < 0 (negative equity)   → High
4. net_profit_margin_pct < -10            → High
5. free_cash_flow_millions < -500         → Elevated
6. current_ratio < 1.3                    → Elevated
7. debt_to_equity > 3.0                   → Elevated
8. net_profit_margin_pct < 0              → Elevated
9. interest_coverage < 3.0               → Moderate
10. debt_to_equity > 1.5                  → Moderate
11. Otherwise                             → Low
"""


def classify(ratios: dict, sector: str = "") -> tuple[str, str]:
    """Apply rule-based classification to ratios. Returns (rating, reason)."""
    cr = ratios.get("current_ratio")
    ic = ratios.get("interest_coverage")
    dte = ratios.get("debt_to_equity")
    npm = ratios.get("net_profit_margin_pct")
    fcf = ratios.get("free_cash_flow_millions")

    is_bank = sector == "banking"

    if not is_bank:
        if cr is not None and cr < 1.0:
            return "High", f"Current ratio {cr} < 1.0 — liabilities exceed short-term assets."
        if dte is not None and dte < 0:
            return "High", f"Negative equity (D/E={dte}) — liabilities exceed total assets."
        if dte is not None and dte > 3.0:
            return "Elevated", f"High leverage (D/E={dte}) increases financial fragility."
        if cr is not None and cr < 1.3:
            return "Elevated", f"Current ratio {cr} is thin — liquidity risk is present."
        if dte is not None and dte > 1.5:
            return "Moderate", f"Debt/equity {dte} is above the median for investment-grade firms."

    if ic is not None and ic < 1.5:
        return "High", f"Interest coverage {ic}x — insufficient earnings to cover interest expense."
    if npm is not None and npm < -10:
        return "High", f"Net profit margin {npm}% reflects severe operating losses."
    if fcf is not None and fcf < -500:
        return "Elevated", f"Negative free cash flow ${fcf}M indicates cash burn."
    if npm is not None and npm < 0:
        return "Elevated", f"Negative net margin {npm}% — company is not profitable."
    if ic is not None and ic < 3.0:
        return "Moderate", f"Interest coverage {ic}x warrants monitoring."

    return "Low", "All key ratios are within healthy ranges. No material financial risk signals detected."


async def run_baseline(ticker: str) -> dict:
    """Run the single-agent baseline on a ticker. Returns rating dict."""
    try:
        financials = load_financials(ticker)
    except FileNotFoundError:
        return {"rating": "Unknown", "rationale": f"No data found for {ticker}."}

    ratios = compute_ratios(financials)
    sector = financials.get("sector", "")

    if settings.mock_llm:
        rating, reason = classify(ratios, sector=sector)
        rationale = (
            f"[Single-Agent Baseline — Rule-Based] {reason}\n\n"
            f"Key ratios: current_ratio={ratios.get('current_ratio')}, "
            f"debt_to_equity={ratios.get('debt_to_equity')}, "
            f"interest_coverage={ratios.get('interest_coverage')}, "
            f"net_profit_margin={ratios.get('net_profit_margin_pct')}%.\n\n"
            f"Note: This baseline uses ONLY quantitative ratios. It has no qualitative "
            f"analysis, no filing review, and no adversarial debate. "
            f"For SVB, this produces a misleadingly benign rating because the "
            f"$15.16B HTM unrealized losses and 94% uninsured deposit concentration "
            f"are invisible to pure ratio analysis."
        )
    else:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import SystemMessage, HumanMessage

        llm = ChatOpenAI(
            model=settings.model_quant,
            openai_api_key=settings.openai_api_key,
            temperature=0.1,
        )
        prompt = (
            f"You are a financial risk analyst. Assess {ticker}'s risk using only these ratios:\n"
            f"{json.dumps(ratios, indent=2)}\n\n"
            f"Return JSON: {{\"rating\": \"Low|Moderate|Elevated|High\", \"rationale\": \"...\"}}"
        )
        response = await llm.ainvoke([
            SystemMessage(content="Rate financial risk from provided ratios only. Respond with JSON."),
            HumanMessage(content=prompt),
        ])
        parsed = json.loads(response.content)
        rating = parsed.get("rating", "Moderate")
        rationale = "[Single-Agent Baseline — LLM] " + parsed.get("rationale", "")

    return {
        "rating": rating,
        "rationale": rationale,
        "ratios_used": ratios,
        "method": "single-agent-baseline",
    }
