from ddgs import DDGS

from resilient_research_agents.models import SubQuestion, WorkerResult
from resilient_research_agents.llm import LLM, Search
from resilient_research_agents.planner import build_llm


SEARCH_RESULTS_PER_QUERY: int = 5


class DuckDuckGoSearch:
    """Wraps the DuckDuckGo search API and normalizes response keys to {"title", "link", "snippet"}."""
    
    def text(self, query: str, max_results: int = SEARCH_RESULTS_PER_QUERY) -> list[dict[str, str]]:
        """
        Search DuckDuckGo and normalize the response keys.
        
        Args:
            query: The search query
            max_results: Maximum number of results to return
            
        Returns:
            List of dicts with keys: {"title": str, "link": str, "snippet": str}
        """
        results = DDGS().text(query, max_results=max_results)
        
        # Normalize ddgs v9 keys to our internal format
        normalized = []
        for r in results:
            normalized.append({
                "title": r.get("title", ""),
                "link": r.get("href", ""),
                "snippet": r.get("body", ""),
            })
        
        return normalized


WORKER_PROMPT = """You are a research worker. Given the sub-question and numbered search results below, produce a short factual answer (max ~150 words) and cite the links actually used inline as [1]-style markers mapped to the numbered results.

Sub-question: {question}

Search results:
{results}

Your response should be a short factual answer citing the sources used.
"""


def _format_results(results: list[dict[str, str]]) -> str:
    """Format search results as numbered list for the prompt."""
    formatted = []
    for i, r in enumerate(results, start=1):
        formatted.append(f"{i}. Title: {r['title']}\n   Link: {r['link']}\n   Snippet: {r['snippet']}")
    return "\n\n".join(formatted)


def _extract_sources_from_findings(findings: str, all_links: list[str]) -> list[str]:
    """
    Extract sources from findings text.
    
    Decision: Use all result links in original order (not only cited ones).
    This is simple, predictable, and documented.
    
    Args:
        findings: The LLM-generated findings text
        all_links: All search result links in original order
        
    Returns:
        Deduplicated list of all links in original order
    """
    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for link in all_links:
        if link not in seen:
            seen.add(link)
            deduped.append(link)
    return deduped


async def _research(sub_question: SubQuestion, llm: LLM, search: Search) -> WorkerResult:
    """
    Core research logic: search for the sub-question, generate findings with the LLM, and return a WorkerResult.
    
    Args:
        sub_question: The SubQuestion to research
        llm: LLM object for generating findings
        search: Search object for retrieving web results
        
    Returns:
        A WorkerResult with findings and sources
    """
    # Perform search
    results = search.text(sub_question.question, max_results=SEARCH_RESULTS_PER_QUERY)
    
    # Extract all links from results
    all_links = [r["link"] for r in results]
    
    # Format results for the prompt
    formatted_results = _format_results(results)
    
    # Generate findings with the LLM
    prompt = WORKER_PROMPT.format(question=sub_question.question, results=formatted_results)
    response = await llm.ainvoke(prompt)
    findings = response.content
    
    # Extract sources (use all links in original order, deduplicated)
    sources = _extract_sources_from_findings(findings, all_links)
    
    return WorkerResult(
        sub_question_id=sub_question.id,
        findings=findings,
        sources=sources,
        status="success"
    )


async def run(sub_question: SubQuestion, llm: LLM | None = None, search: Search | None = None) -> WorkerResult:
    """
    Research a sub-question by searching the web and generating findings with an LLM.
    
    Args:
        sub_question: The SubQuestion to research
        llm: Optional LLM object (if None, a default ChatAnthropic is constructed)
        search: Optional Search object (if None, a DuckDuckGoSearch is used)
        
    Returns:
        A WorkerResult with findings and sources
    """
    if llm is None:
        llm = build_llm()
    
    if search is None:
        search = DuckDuckGoSearch()
    
    return await _research(sub_question, llm, search)
