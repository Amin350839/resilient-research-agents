import pytest
from types import SimpleNamespace
from resilient_research_agents.models import SubQuestion
from resilient_research_agents.worker import DuckDuckGoSearch, run, SEARCH_RESULTS_PER_QUERY


class FakeLLM:
    """Fake LLM that returns canned responses for testing."""
    
    def __init__(self, content: str):
        self.content = content
        self.prompts: list[str] = []
    
    async def ainvoke(self, prompt: str) -> SimpleNamespace:
        self.prompts.append(prompt)
        return SimpleNamespace(content=self.content)


class FakeSearch:
    """Fake Search that returns canned results for testing."""
    
    def __init__(self, results: list[dict[str, str]]):
        self.results = results
        self.queries: list[str] = []
    
    def text(self, query: str, max_results: int = SEARCH_RESULTS_PER_QUERY) -> list[dict[str, str]]:
        self.queries.append(query)
        return self.results


@pytest.mark.asyncio
async def test_worker_run_success():
    """Worker run returns success with findings and all sources in order."""
    # Create a fake LLM and Search
    fake_search = FakeSearch([
        {"title": "Result 1", "link": "https://example.com/1", "snippet": "Snippet 1"},
        {"title": "Result 2", "link": "https://example.com/2", "snippet": "Snippet 2"},
        {"title": "Result 3", "link": "https://example.com/3", "snippet": "Snippet 3"},
        {"title": "Result 4", "link": "https://example.com/4", "snippet": "Snippet 4"},
        {"title": "Result 5", "link": "https://example.com/5", "snippet": "Snippet 5"},
    ])
    
    fake_llm = FakeLLM(content="Here is my research finding [1][2][3]")
    
    sub_question = SubQuestion(id=1, question="What is AI?")
    
    result = await run(sub_question, llm=fake_llm, search=fake_search)
    
    assert result.status == "success"
    assert result.findings == "Here is my research finding [1][2][3]"
    assert result.sources == [
        "https://example.com/1",
        "https://example.com/2",
        "https://example.com/3",
        "https://example.com/4",
        "https://example.com/5",
    ]
    assert fake_search.queries == ["What is AI?"]


@pytest.mark.asyncio
async def test_worker_run_dedup_sources():
    """Worker run deduplicates sources while preserving order."""
    # Create fake search with duplicate links
    fake_search = FakeSearch([
        {"title": "Result 1", "link": "https://example.com/1", "snippet": "Snippet 1"},
        {"title": "Result 2", "link": "https://example.com/2", "snippet": "Snippet 2"},
        {"title": "Result 3", "link": "https://example.com/1", "snippet": "Duplicate link"},
        {"title": "Result 4", "link": "https://example.com/3", "snippet": "Snippet 4"},
    ])
    
    fake_llm = FakeLLM(content="Findings with citations")
    
    sub_question = SubQuestion(id=2, question="How does AI work?")
    
    result = await run(sub_question, llm=fake_llm, search=fake_search)
    
    assert result.status == "success"
    # Sources should be deduplicated: /1, /2, /3 (the second /1 is removed)
    assert result.sources == [
        "https://example.com/1",
        "https://example.com/2",
        "https://example.com/3",
    ]
