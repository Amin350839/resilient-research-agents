import pytest
from resilient_research_agents.graph import build_graph
from tests.fakes import FakeLLM, FakeSearch


@pytest.mark.asyncio
async def test_full_run_collects_three_results():
    """Graph run successfully collects 3 worker results via parallel fan-out."""
    fake_llm = FakeLLM(payload='["What is LangGraph?", "How does it work?", "What are its features?"]')
    fake_search = FakeSearch()

    graph = build_graph()
    initial_state = {
        "question": "What is LangGraph?",
        "llm": fake_llm,
        "search": fake_search,
    }

    output = await graph.ainvoke(initial_state)

    assert "results" in output
    results = output["results"]
    assert len(results) == 3
    
    # Verify sorted by sub_question_id
    ids = [r.sub_question_id for r in results]
    assert ids == [1, 2, 3]

    # Verify all succeeded
    for r in results:
        assert r.status == "success"
        assert r.findings == fake_llm.worker_payload
        assert len(r.sources) == 3


@pytest.mark.asyncio
async def test_workers_run_concurrently():
    """Workers execute in parallel, verified by peak active concurrency."""
    fake_llm = FakeLLM(payload='["What is LangGraph?", "How does it work?", "What are its features?"]')
    fake_search = FakeSearch()

    graph = build_graph()
    initial_state = {
        "question": "Concurrent execution test",
        "llm": fake_llm,
        "search": fake_search,
    }

    await graph.ainvoke(initial_state)

    # Peak concurrency should have reached at least 2 due to parallel workers
    assert fake_llm.peak >= 2
