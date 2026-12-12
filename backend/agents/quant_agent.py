from langchain_core.runnables import RunnableConfig
from backend.graph.state import RiskAssessmentState, Evidence
from backend.tools.ratio_calculator import compute_ratios, flag_ratio_anomalies
from backend.llm.models import get_llm
from backend.config import settings
from backend.llm.utils import parse_llm_json
import backend.prompts.quant as prompt_mod

MOCK_NARRATIVES = {
    "info": [
        "Revenue growth trend is positive over the last three fiscal years.",
        "Operating cash flow is strong and covers capital expenditure comfortably.",
        "Cash and equivalents position is adequate for near-term obligations.",
    ],
    "warn": ["Free cash flow turned slightly negative in the most recent period."],
    "critical": ["Company is operating with negative equity, indicating liabilities exceed total assets."],
}


async def run(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    ticker = state["company"]
    financials = state["financials"]

    ratios = compute_ratios(financials)
    flags = flag_ratio_anomalies(ratios, profile=financials.get("profile", ""), sector=financials.get("sector", ""))

    statements = {
        "income_statement": financials.get("income_statement", {}),
        "balance_sheet": financials.get("balance_sheet", {}),
        "cash_flow": financials.get("cash_flow", {}),
    }

    if settings.mock_llm:
        raw_findings = _mock_findings(flags, financials)
    else:
        raw_findings = await _llm_findings(ticker, ratios, statements)

    evidence: list[Evidence] = [
        Evidence(
            id=f"Q{i + 1}",
            source="quant",
            statement=f["statement"],
            severity=f["severity"],
        )
        for i, f in enumerate(raw_findings)
    ]

    return {
        "quant_findings": {"ratios": ratios, "flags": flags},
        "_quant_evidence": evidence,
    }


def _mock_findings(flags: list, financials: dict) -> list[dict]:
    findings = []
    profile = financials.get("profile", "strong")

    for flag in flags:
        findings.append({"statement": flag["note"], "severity": flag["severity"]})

    if profile == "strong":
        findings += [
            {"statement": f"Current ratio of {financials.get('balance_sheet',{}).get('current_assets',0) / max(financials.get('balance_sheet',{}).get('current_liabilities',1),1):.1f}x reflects healthy short-term liquidity.", "severity": "info"},
            {"statement": "Strong free cash flow generation underpins financial flexibility.", "severity": "info"},
            {"statement": "Revenue and earnings have shown consistent growth over the period.", "severity": "info"},
        ]
    elif profile in ("mixed", "distressed"):
        if not any(f["severity"] == "warn" for f in findings):
            findings.append({"statement": "Debt levels are elevated relative to sector peers.", "severity": "warn"})
        findings.append({"statement": "Revenue growth has been inconsistent, with margin pressure evident.", "severity": "warn"})
    elif profile == "hidden-risk":
        findings += [
            {"statement": "Capital adequacy ratios appear within regulatory thresholds on a surface reading.", "severity": "info"},
            {"statement": "Net interest margin has declined as rising rates compress the spread on the loan book.", "severity": "warn"},
            {"statement": "Reported profitability metrics look adequate; net income is positive.", "severity": "info"},
        ]

    return findings[:8]


async def _llm_findings(ticker: str, ratios: dict, statements: dict) -> list[dict]:
    llm = get_llm("quant")
    from langchain_core.messages import SystemMessage, HumanMessage
    response = await llm.ainvoke([
        SystemMessage(content=prompt_mod.SYSTEM),
        HumanMessage(content=prompt_mod.user_prompt(ticker, ratios, statements)),
    ])
    parsed = parse_llm_json(response.content)
    return parsed.get("findings", [])
