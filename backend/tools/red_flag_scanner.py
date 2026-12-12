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
    "regulatory", "fda", "faa",
    "concentration risk", "customer concentration",
    "supply chain disruption",
    "operating loss", "net loss",
    "dividend suspension", "dividend cut",
    "management departure", "ceo resignation",
    "credit downgrade", "rating downgrade",
]


NEGATIONS = ("no ", "not ", "without ", "absence of ", "free of ")


def _is_negated(text_lower: str, idx: int, window: int = 40) -> bool:
    """True if the keyword at idx sits in a negated phrase, e.g. 'no going-concern language'."""
    before = text_lower[max(0, idx - window):idx]
    # only look back within the same sentence
    before = re.split(r"[.!?\n]", before)[-1]
    return any(neg in before for neg in NEGATIONS)


def _first_affirmed(text_lower: str, keyword: str) -> int:
    """Index of the first whole-word, non-negated occurrence of keyword, or -1."""
    for m in re.finditer(r"(?<![a-z])" + re.escape(keyword) + r"(?![a-z])", text_lower):
        if not _is_negated(text_lower, m.start()):
            return m.start()
    return -1


def scan(text: str) -> list[dict]:
    """Return found red flags with severity and surrounding context.

    Matches whole words only and skips negated mentions
    ("no going-concern language" is a clean signal, not a red flag).
    """
    text_lower = text.lower()
    findings = []
    seen_keywords = set()

    for severity, keywords in (("critical", CRITICAL_KEYWORDS), ("warn", WARN_KEYWORDS)):
        for keyword in keywords:
            if keyword in seen_keywords:
                continue
            idx = _first_affirmed(text_lower, keyword)
            if idx == -1:
                continue
            seen_keywords.add(keyword)
            findings.append({
                "keyword": keyword,
                "severity": severity,
                "context": _extract_context(text, idx, len(keyword), chars=200),
            })

    return findings


def _extract_context(text: str, idx: int, length: int, chars: int = 200) -> str:
    start = max(0, idx - chars // 2)
    end = min(len(text), idx + length + chars // 2)
    snippet = text[start:end].strip()
    return f"...{snippet}..."
