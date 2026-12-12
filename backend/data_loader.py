import json
from pathlib import Path
from backend.config import settings


def load_financials(ticker: str) -> dict:
    path = settings.financials_dir / f"{ticker}.json"
    if not path.exists():
        raise FileNotFoundError(f"No financials for {ticker}")
    with open(path) as f:
        return json.load(f)


def load_filing(ticker: str) -> str:
    path = settings.filings_dir / f"{ticker}.md"
    if not path.exists():
        return ""
    return path.read_text()


def list_companies() -> list[dict]:
    companies = []
    for path in sorted(settings.financials_dir.glob("*.json")):
        with open(path) as f:
            data = json.load(f)
        companies.append({
            "ticker": data["ticker"],
            "name": data["company"],
            "profile": data.get("profile", "unknown"),
        })
    return companies
