import pytest
from resilient_research_agents.models import SubQuestion
from resilient_research_agents.worker import run
from tests.fakes import FakeLLM, FakeSearch


@pytest.mark.asyncio
async def test_worker_times_out_and_falls_back():
    """Worker with inject_failure=True times out and uses fallback."""
    sub_question = SubQuestion(id=2, question="slow worker")
    fake_llm = FakeLLM(payload="should not be used")
    fake_search = FakeSearch()

    result = await run(
        sub_question,
        llm=fake_llm,
        search=fake_search,
        inject_failure=True,
        timeout_seconds=0.1,
    )

    assert result.status == "fallback"
    assert "Fallback answer" in result.findings
    assert result.sources == ["https://example.com/fallback"]


@pytest.mark.asyncio
async def test_worker_normal_path_success():
    """Worker without failure injection succeeds."""
    sub_question = SubQuestion(id=1, question="What is AI?")
    fake_llm = FakeLLM(worker_payload="AI is artificial intelligence.")
    fake_search = FakeSearch()

    result = await run(
        sub_question,
        llm=fake_llm,
        search=fake_search,
        inject_failure=False,
    )

    assert result.status == "success"
    assert result.findings == "AI is artificial intelligence."
