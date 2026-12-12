import re
import json


def parse_llm_json(text: str) -> dict:
    """Parse JSON from an LLM response that may be wrapped in markdown code fences."""
    text = text.strip()
    # strip ```json ... ``` or ``` ... ```
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if match:
        text = match.group(1).strip()
    return json.loads(text)
