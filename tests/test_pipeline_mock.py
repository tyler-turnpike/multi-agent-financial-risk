"""End-to-end run of the LangGraph pipeline in mock mode (no API key, deterministic)."""
import asyncio
import json
import os

import pytest

os.environ["MOCK_LLM"] = "1"

from backend.api.main import _stream_assessment  # noqa: E402


def run(company):
    async def go():
        return [json.loads(e["data"]) async for e in _stream_assessment(company, True)]
    return asyncio.run(go())


def verdict(events, kind="verdict"):
    return next(e["data"]["rating"] for e in events if e["type"] == kind)


def test_clean_auditor_opinion_is_not_flagged():
    # regression: "no going-concern language" used to be scanned as a critical flag
    events = run("MSFT")
    qual = next(e["data"]["evidence"] for e in events if e["type"] == "qualitative_findings")
    assert all(x["severity"] != "critical" for x in qual)
    assert verdict(events) == "Low"


def test_svb_debate_beats_baseline():
    events = run("SVB")
    assert verdict(events) == "High"
    assert verdict(events, "baseline") == "Moderate"


def test_stream_shape():
    types = [e["type"] for e in run("JNJ")]
    assert types[-1] == "done"
    assert "quant_findings" in types and "qualitative_findings" in types
    assert types.count("debate_turn") >= 2
    assert "error" not in types
