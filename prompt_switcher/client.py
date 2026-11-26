"""HTTP client for OpenAI-compatible chat endpoints (default Ollama)."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass


class LLMError(Exception):
    """Raised when the LLM endpoint cannot be reached or returns an error."""


@dataclass
class ChatResponse:
    content: str
    model: str
    raw: dict


def chat(
    endpoint: str,
    model: str,
    system_prompt: str,
    user_message: str,
    timeout: float = 60.0,
) -> ChatResponse:
    """Send a chat completion request and return the assistant's reply."""
    base = endpoint.rstrip("/")
    url = f"{base}/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise LLMError(f"endpoint returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise LLMError(f"could not reach endpoint {endpoint}: {exc}") from exc

    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as exc:
        raise LLMError(f"invalid JSON from endpoint: {exc}") from exc

    try:
        content = parsed["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise LLMError(f"unexpected response shape: {parsed!r}") from exc

    return ChatResponse(
        content=content or "",
        model=parsed.get("model", model),
        raw=parsed,
    )
