import json
import sys
from typing import Any, Callable, Coroutine
import asyncio


def log_event(event: dict) -> None:
    # Minimal implementation: write JSON line to stdout
    json.dump(event, sys.stdout)
    sys.stdout.write("\n")


async def retry_async(
    coro_factory: Callable[..., Coroutine[Any, Any, Any]],
    retries: int = 2,
    backoff: float = 1.5,
    base: float = 2.0,
) -> Any:
    # Retry with exponential backoff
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
