import json
import sys
import asyncio
from datetime import datetime
from typing import Any, Callable, Coroutine

from pathlib import Path

RUNS_DIR = Path("runs")


FALLBACK_ANSWER = "Fallback answer: concise summary."
FALLBACK_SOURCES = ["https://example.com/fallback"]


def log_event(event: dict) -> None:
    """Log an event as a JSON line to runs/<timestamp>.jsonl."""
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    log_file = RUNS_DIR / f"{timestamp}.jsonl"
    event["timestamp"] = datetime.utcnow().isoformat()
    with log_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


async def retry_async(
    coro_factory: Callable[..., Coroutine[Any, Any, Any]],
    retries: int = 2,
    backoff: float = 1.5,
    base: float = 2.0,
) -> Any:
    """Retry an async callable with exponential backoff."""
    attempt = 0
    last_exception: Exception | None = None
    while attempt <= retries:
        try:
            coro = coro_factory()
            return await coro
        except Exception as e:
            last_exception = e
            if attempt < retries:
                delay = backoff * (base**attempt)
                await asyncio.sleep(delay)
                attempt += 1
            else:
                raise last_exception


async def with_timeout(coro: Any, seconds: float) -> Any:
    """Run a coroutine with a timeout."""
    try:
        return await asyncio.wait_for(coro, timeout=seconds)
    except asyncio.TimeoutError as e:
        raise e
