import json
import re
import time

import anthropic

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 4096


def _strip_fences(text: str) -> str:
    """Remove Markdown code fences defensively."""
    text = text.strip()
    # ```json ... ``` or ``` ... ```
    text = re.sub(r"^```(?:json)?\s*\n?", "", text)
    text = re.sub(r"\n?```\s*$", "", text)
    return text.strip()


def generate_ideas(prompt: str) -> list[dict]:
    """Call Claude, return parsed list of idea dicts. Retries once on failure."""
    client = anthropic.Anthropic()

    def _call() -> str:
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    raw = None
    try:
        raw = _call()
    except anthropic.APIError:
        time.sleep(2)
        raw = _call()  # one retry

    cleaned = _strip_fences(raw)
    try:
        ideas = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Claude returned non-JSON output. Raw response:\n\n{raw}"
        ) from exc

    if not isinstance(ideas, list):
        raise ValueError(
            f"Expected a JSON array from Claude, got {type(ideas).__name__}. Raw:\n\n{raw}"
        )

    return ideas
