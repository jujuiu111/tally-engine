"""Optional advisory text with no billing or mutation capability."""
import json
import os
from urllib.request import Request, urlopen

from tally.detect import Flag


def explain(flag: Flag, use_api: bool = False) -> tuple[str, str]:
    fallback = f"{flag.detail} {flag.recommendation}"
    key = os.getenv("OPENAI_API_KEY")
    if not (use_api and key):
        return fallback, "Rules"
    body = {
        "model": os.getenv("OPENAI_MODEL") or "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "Give one short explanation and verification step for a billing reviewer. Do not calculate amounts or give replacement values."},
            {"role": "user", "content": f"Signal: {flag.kind}. Evidence: {flag.detail} Guidance: {flag.recommendation}"},
        ],
        "max_tokens": 160,
    }
    request = Request("https://api.openai.com/v1/chat/completions",
                      data=json.dumps(body).encode(),
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                      method="POST")
    try:
        with urlopen(request, timeout=8) as response:
            result = json.load(response)["choices"][0]["message"]["content"].strip()
        if result:
            return result, "AI advisory"
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        pass
    return fallback, "Rules (API unavailable)"
