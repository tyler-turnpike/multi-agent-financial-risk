from langchain_core.runnables import RunnableConfig
from backend.graph.state import RiskAssessmentState, Evidence
from backend.tools.red_flag_scanner import scan
from backend.tools.filing_retriever import retrieve
from backend.data_loader import load_filing
from backend.llm.models import get_llm
from backend.llm.utils import parse_llm_json
from backend.config import settings
import backend.prompts.qualitative as prompt_mod


async def run(state: RiskAssessmentState, config: RunnableConfig) -> dict:
    ticker = state["company"]
    filing_text = load_filing(ticker)

    if settings.mock_llm:
        raw_findings = _mock_findings(ticker, filing_text)
    else:
        excerpts = retrieve(ticker, "risk factors going concern liquidity litigation") or [filing_text[:3000]]
        raw_findings = await _llm_findings(ticker, excerpts)

    evidence: list[Evidence] = [
        Evidence(
            id=f"QL{i + 1}",
            source="qualitative",
            statement=f["statement"],
            severity=f["severity"],
        )
        for i, f in enumerate(raw_findings)
    ]

    return {
        "qualitative_findings": {"red_flags": raw_findings},
        "_qual_evidence": evidence,
    }


def _mock_findings(ticker: str, filing_text: str) -> list[dict]:
    flags = scan(filing_text)
    findings = []

    for flag in flags[:6]:
        findings.append({
            "statement": f"Filing contains language around '{flag['keyword']}': {flag['context'][:200].strip()}",
            "severity": flag["severity"],
        })

    if not findings:
        findings.append({
            "statement": "No significant red flags detected in available filing excerpts; tone is constructive.",
            "severity": "info",
        })

    return findings


async def _llm_findings(ticker: str, excerpts: list[str]) -> list[dict]:
    llm = get_llm("qualitative")
    from langchain_core.messages import SystemMessage, HumanMessage
    response = await llm.ainvoke([
        SystemMessage(content=prompt_mod.SYSTEM),
        HumanMessage(content=prompt_mod.user_prompt(ticker, excerpts)),
    ])
    parsed = parse_llm_json(response.content)
    return parsed.get("findings", [])
