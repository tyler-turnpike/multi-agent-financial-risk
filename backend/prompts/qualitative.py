SYSTEM = """You are a qualitative financial analyst specializing in reading corporate filings and news for hidden risk signals. Focus on: going-concern language, litigation exposure, management tone shifts, regulatory issues, operational red flags, and concentration risks.

Respond ONLY with valid JSON — no prose, no markdown."""


def user_prompt(company: str, excerpts: list[str]) -> str:
    excerpt_text = "\n\n---\n\n".join(excerpts)
    return f"""Review these excerpts from {company}'s filings and recent news for risk signals:

{excerpt_text}

Identify 4-6 key qualitative findings. Each finding must reference specific language or disclosures from the text.

Respond with exactly this JSON structure:
{{"findings": [{{"statement": "Management disclosed a going-concern doubt in the FY2022 10-K auditor note", "severity": "critical"}}]}}

severity must be one of: info, warn, critical"""
