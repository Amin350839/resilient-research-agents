import pytest
from types import SimpleNamespace
from resilient_research_agents.planner import create_plan


class FakeLLM:
    """Fake LLM that returns canned responses for testing."""
    
    def __init__(self, payload: str):
        self.payload = payload
        self.prompts: list[str] = []
    
    async def ainvoke(self, prompt: str) -> SimpleNamespace:
        self.prompts.append(prompt)
        return SimpleNamespace(content=self.payload)


@pytest.mark.asyncio
async def test_create_plan_valid_json_array():
    """Valid JSON array of 3 sub-questions creates a Plan with 3 SubQuestions."""
    fake_llm = FakeLLM(payload='["What is AI?", "How does AI work?", "What are AI applications?"]')
    
    plan = await create_plan("Artificial Intelligence", llm=fake_llm)
    
    assert len(plan.sub_questions) == 3
    assert plan.sub_questions[0].id == 1
    assert plan.sub_questions[0].question == "What is AI?"
    assert plan.sub_questions[1].id == 2
    assert plan.sub_questions[1].question == "How does AI work?"
    assert plan.sub_questions[2].id == 3
    assert plan.sub_questions[2].question == "What are AI applications?"
    assert plan.question == "Artificial Intelligence"


@pytest.mark.asyncio
async def test_create_plan_json_in_code_fence():
    """JSON array wrapped in markdown code fence is still parsed correctly."""
    fake_llm = FakeLLM(payload='```json\n["What is AI?", "How does AI work?", "What are AI applications?"]\n```')
    
    plan = await create_plan("Artificial Intelligence", llm=fake_llm)
    
    assert len(plan.sub_questions) == 3
    assert plan.sub_questions[0].question == "What is AI?"
    assert plan.sub_questions[1].question == "How does AI work?"
    assert plan.sub_questions[2].question == "What are AI applications?"


@pytest.mark.asyncio
async def test_create_plan_array_wrong_length():
    """Array of 2 sub-questions raises ValueError."""
    fake_llm = FakeLLM(payload='["What is AI?", "How does AI work?"]')
    
    with pytest.raises(ValueError) as exc_info:
        await create_plan("Artificial Intelligence", llm=fake_llm)
    
    assert "3 sub-questions" in str(exc_info.value)


@pytest.mark.asyncio
async def test_create_plan_unparseable_content():
    """Unparseable content (no JSON array) raises ValueError."""
    fake_llm = FakeLLM(payload="sure, here you go")
    
    with pytest.raises(ValueError) as exc_info:
        await create_plan("Artificial Intelligence", llm=fake_llm)
    
    assert "JSON array" in str(exc_info.value) or "does not contain a JSON array" in str(exc_info.value)


@pytest.mark.asyncio
async def test_create_plan_empty_string_in_array():
    """Array containing empty string raises ValueError."""
    fake_llm = FakeLLM(payload='["What is AI?", "", "What are AI applications?"]')
    
    with pytest.raises(ValueError) as exc_info:
        await create_plan("Artificial Intelligence", llm=fake_llm)
    
    assert "non-empty string" in str(exc_info.value) or "not a non-empty string" in str(exc_info.value)


@pytest.mark.asyncio
async def test_create_plan_non_string_in_array():
    """Array containing non-string element raises ValueError."""
    fake_llm = FakeLLM(payload='["What is AI?", 123, "What are AI applications?"]')
    
    with pytest.raises(ValueError) as exc_info:
        await create_plan("Artificial Intelligence", llm=fake_llm)
    
    assert "non-empty string" in str(exc_info.value) or "not a non-empty string" in str(exc_info.value)
