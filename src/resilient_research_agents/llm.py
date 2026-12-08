"""LLM protocol and Claude client implementation."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class LLM(Protocol):
    async def ainvoke(self, prompt: str) -> Any:
        # returns an object with .content: str
        ...


@runtime_checkable
class Search(Protocol):
    def text(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        # returns {"title": str, "link": str, "snippet": str}
        ...


class _ContentWrapper:
    """Wraps a string to have a .content attribute like langchain messages."""
    def __init__(self, content: str):
        self.content = content


class ClaudeClient:
    """Minimal Anthropic Messages API client."""

    def __init__(
        self,
        base_url: str = "https://api.anthropic.com",
        api_key: str = "",
        model: str = "claude-sonnet-4-5",
        timeout: float = 90.0,
        max_retries: int = 3,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries

    def chat(
        self,
        system: str,
        user: str,
        max_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> str:
        """One user-turn completion. Returns concatenated text blocks."""
        url = f"{self.base_url}/v1/messages"
        payload: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": user}],
        }
        if system:
            payload["system"] = system

        body = json.dumps(payload).encode("utf-8")
        headers = {
            "content-type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            req = urllib.request.Request(
                url, data=body, headers=headers, method="POST"
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    parts = [
                        b.get("text", "")
                        for b in data.get("content", [])
                        if isinstance(b, dict) and b.get("type") == "text"
                    ]
                    return "".join(parts).strip()
            except urllib.error.HTTPError as e:
                if 400 <= e.code < 500:
                    detail = e.read().decode("utf-8", "replace")[:500]
                    raise RuntimeError(f"HTTP {e.code} from LLM: {detail}") from e
                last_error = e
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
                last_error = e
            if attempt < self.max_retries:
                time.sleep(2.0 * attempt)
        raise RuntimeError(
            f"LLM call failed after {self.max_retries} attempts: {last_error}"
        )


def build_client() -> ClaudeClient:
    """Build a ClaudeClient from the environment."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Export it or add it to your .env file."
        )
    base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")
    return ClaudeClient(base_url=base_url, api_key=api_key, model=model)


class FreeLLMClient:
    """Wrapper around ClaudeClient to match the LLM protocol."""

    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.client = build_client()
        if model != self.client.model:
            self.client = ClaudeClient(
                base_url=self.client.base_url,
                api_key=self.client.api_key,
                model=model,
                timeout=self.client.timeout,
                max_retries=self.client.max_retries,
            )

    async def ainvoke(self, prompt: str) -> _ContentWrapper:
        """Call the LLM and return an object with .content."""
        text = self.client.chat("", prompt, max_tokens=2048, temperature=0.2)
        return _ContentWrapper(text)


def build_llm(model: str | None = None) -> FreeLLMClient:
    """Build the LLM client."""
    model = model or os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")
    return FreeLLMClient(model=model)
