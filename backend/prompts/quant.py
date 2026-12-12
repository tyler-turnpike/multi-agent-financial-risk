import json

SYSTEM = """You are a quantitative financial analyst. Given pre-computed financial ratios and raw statements, identify the most important risk-relevant findings. Focus on: liquidity, solvency, leverage, profitability trends, and cash flow quality.

Be objective and evidence-based. Respond ONLY with valid JSON — no prose, no markdown."""


def user_prompt(company: str, ratios: dict, statements: dict) -> str:
    return f"""Analyze {company}'s financial health from these computed ratios and statements:

RATIOS:
{json.dumps(ratios, indent=2)}

KEY STATEMENTS (in millions, local currency):
{json.dumps(statements, indent=2)}

Identify 5-8 key findings. Each finding must be a single clear observation about a specific metric or trend.

Respond with exactly this JSON structure:
{{"findings": [{{"statement": "Current ratio of 1.8 indicates adequate short-term liquidity", "severity": "info"}}]}}

severity must be one of: info, warn, critical"""
