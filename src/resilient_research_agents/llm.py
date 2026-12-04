"""LLM protocol and wrapper for the free LLM pool."""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Protocol, runtime_checkable

# Add goal-browser-agent to path for its working LLM client
sys.path.insert(0, r"C:/Users/Werghi Amine/Desktop/goal-browser-agent/src")
from agent.llm import ClaudeClient, build_client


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


class FreeLLMClient:
    """Wrapper around the goal-browser-agent's ClaudeClient to match the LLM protocol."""

    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.client = build_client()
        # Override model if needed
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
        # The underlying chat method is synchronous
        text = self.client.chat("", prompt, max_tokens=2048, temperature=0.2)
        return _ContentWrapper(text)


def build_llm(model: str | None = None) -> FreeLLMClient:
    """Build the free LLM client."""
    model = model or os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")
    return FreeLLMClient(model=model)
