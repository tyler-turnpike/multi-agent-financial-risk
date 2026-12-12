import re

CRITICAL_KEYWORDS = [
    "going concern", "going-concern",
    "material weakness", "material weaknesses",
    "bankruptcy", "chapter 11", "chapter 7",
    "held-to-maturity", "unrealized loss", "unrealized losses",
    "uninsured deposits", "deposit concentration",
    "covenant violation", "default", "cross-default",
    "sec investigation", "sec subpoena", "doj investigation",
    "restatement", "restate",
    "liquidity crisis", "liquidity risk",
]

WARN_KEYWORDS = [
    "impairment", "write-down", "write-off",
    "restructuring", "workforce reduction", "layoffs",
    "litigation", "lawsuit", "settlement",
    "regulatory", "fda", "faa", "faа scrutiny",
    "concentration risk", "customer concentration",
    "supply chain disruption",
    "operating loss", "net loss",
    "dividend suspension", "dividend cut",
    "management departure", "ceo resignation",
    "credit downgrade", "rating downgrade",
]


def scan(text: str) -> list[dict]:
    """Return found red flags with severity and surrounding context."""
    text_lower = text.lower()
    findings = []
    seen_keywords = set()

    for keyword in CRITICAL_KEYWORDS:
        if keyword in text_lower and keyword not in seen_keywords:
            seen_keywords.add(keyword)
            context = _extract_context(text, keyword, chars=200)
            findings.append({
                "keyword": keyword,
                "severity": "critical",
                "context": context,
            })

    for keyword in WARN_KEYWORDS:
        if keyword in text_lower and keyword not in seen_keywords:
            seen_keywords.add(keyword)
            context = _extract_context(text, keyword, chars=200)
            findings.append({
                "keyword": keyword,
                "severity": "warn",
                "context": context,
            })

    return findings


def _extract_context(text: str, keyword: str, chars: int = 200) -> str:
    idx = text.lower().find(keyword)
    if idx == -1:
        return ""
    start = max(0, idx - chars // 2)
    end = min(len(text), idx + len(keyword) + chars // 2)
    snippet = text[start:end].strip()
    return f"...{snippet}..."
