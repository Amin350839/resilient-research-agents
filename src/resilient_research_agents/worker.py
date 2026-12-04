import asyncio
from typing import Any

from .models import WorkerResult, SubQuestion
from .utils import log_event, retry_async, with_timeout, FALLBACK_ANSWER, FALLBACK_SOURCES

SEARCH_RESULTS_PER_QUERY: int = 5


class DuckDuckGoSearch:
    def __init__(self):
        pass

    def text(self, query: str, max_results: int = SEARCH_RESULTS_PER_QUERY) -> list[dict[str, str]]:
        """Search using DuckDuckGo."""
        try:
            from ddgs import DDGS

            with DDGS() as ddgs:
                raw = list(ddgs.text(query, max_results=max_results))
        except Exception:
            raw = []
        results = []
        for r in raw:
            results.append(
                {
                    "title": r.get("title", ""),
                    "link": r.get("href", r.get("link", "")),
                    "snippet": r.get("body", r.get("snippet", "")),
                }
            )
        return results


async def _call_llm(question: str, llm: Any) -> str:
    """Call LLM with a question."""
    response = await llm.ainvoke(question)
    return getattr(response, "content", str(response))


async def _fallback(question: str) -> str:
    """Cheaper, shorter attempt."""
    await asyncio.sleep(0.1)
    return FALLBACK_ANSWER


async def _research(
    sub_question: SubQuestion,
    llm: Any,
    search: Any,
    timeout_seconds: float = 3.0,
    inject_failure: bool = False,
) -> WorkerResult:
    """Core research logic with timeout, retry, fallback, and failure injection."""
    if search is None:
        search = DuckDuckGoSearch()

    try:
        # Normal path with timeout & retry
        async def _inner():
            if inject_failure:
                # Sleep longer than timeout to provoke failure
                await asyncio.sleep(10)

            findings = await with_timeout(
                _call_llm(sub_question.question, llm),
                seconds=timeout_seconds,
            )
            # Get search results
            results = []
            if search is not None:
                results = search.text(sub_question.question, max_results=SEARCH_RESULTS_PER_QUERY)
            sources = list(dict.fromkeys(r.get("link", "") for r in results if r.get("link")))
            return WorkerResult(
                sub_question_id=sub_question.id,
                findings=findings,
                sources=sources,
                status="success",
            )

        def _inner_wrapper():
            return with_timeout(_inner(), seconds=timeout_seconds)

        result = await retry_async(_inner_wrapper, retries=2, backoff=1.5)
        log_event({"node": "worker", "sub_id": sub_question.id, "status": "success"})
        return result
    except Exception as exc:
        # Fallback path
        findings = await _fallback(sub_question.question)
        log_event(
            {
                "node": "worker",
                "sub_id": sub_question.id,
                "status": "fallback",
                "error": str(exc),
            }
        )
        return WorkerResult(
            sub_question_id=sub_question.id,
            findings=findings,
            sources=FALLBACK_SOURCES,
            status="fallback",
        )


async def run(
    sub_question: SubQuestion,
    llm: Any = None,
    search: Any = None,
    timeout_seconds: float = 3.0,
    inject_failure: bool = False,
) -> WorkerResult:
    """Run worker with timeout, retry, fallback, and optional failure injection."""
    return await _research(
        sub_question,
        llm,
        search,
        timeout_seconds=timeout_seconds,
        inject_failure=inject_failure,
    )
