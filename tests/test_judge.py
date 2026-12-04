import pytest
from resilient_research_agents.models import Plan, SubQuestion, WorkerResult
from resilient_research_agents.judge import judge_node
from tests.fakes import FakeLLM


@pytest.mark.asyncio
async def test_judge_returns_verdicts_and_brief():
    """Judge node produces verdicts and a synthesized brief."""
    plan = Plan(
        question="What is LangGraph?",
        sub_questions=[
            SubQuestion(id=1, question="What is it?"),
            SubQuestion(id=2, question="How does it work?"),
            SubQuestion(id=3, question="Why use it?"),
        ],
    )
    results = [
        WorkerResult(sub_question_id=1, findings="LangGraph is a framework.", sources=["https://example.com/1"], status="success"),
        WorkerResult(sub_question_id=2, findings="It uses state machines.", sources=["https://example.com/2"], status="success"),
        WorkerResult(sub_question_id=3, findings="For complex workflows.", sources=["https://example.com/3"], status="success"),
    ]

    fake_llm = FakeLLM(
        judge_payload='{"verdicts": [{"sub_question_id": 1, "verdict": "pass", "confidence": 0.95, "notes": "good"}, {"sub_question_id": 2, "verdict": "pass", "confidence": 0.9, "notes": "good"}, {"sub_question_id": 3, "verdict": "pass", "confidence": 0.85, "notes": "good"}], "brief": "All sections verified."}'
    )

    state = {
        "question": "What is LangGraph?",
        "plan": plan,
        "results": results,
        "llm": fake_llm,
    }

    out = await judge_node(state)
    assert "verdicts" in out
    assert "brief" in out
    assert len(out["verdicts"]) == 3
    assert out["brief"] == "All sections verified."
    for v in out["verdicts"]:
        assert v.verdict == "pass"


@pytest.mark.asyncio
async def test_judge_marks_missing_for_exception():
    """Judge node marks sections with exceptions as 'missing'."""
    plan = Plan(
        question="What is LangGraph?",
        sub_questions=[
            SubQuestion(id=1, question="What is it?"),
            SubQuestion(id=2, question="How does it work?"),
            SubQuestion(id=3, question="Why use it?"),
        ],
    )
    results = [
        WorkerResult(sub_question_id=1, findings="LangGraph is a framework.", sources=["https://example.com/1"], status="success"),
        Exception("worker 2 timed out"),
        WorkerResult(sub_question_id=3, findings="For complex workflows.", sources=["https://example.com/3"], status="success"),
    ]

    fake_llm = FakeLLM(
        judge_payload='{"verdicts": [{"sub_question_id": 1, "verdict": "pass", "confidence": 0.95, "notes": "good"}, {"sub_question_id": 3, "verdict": "pass", "confidence": 0.85, "notes": "good"}], "brief": "Section 2 is unverified due to timeout."}'
    )

    state = {
        "question": "What is LangGraph?",
        "plan": plan,
        "results": results,
        "llm": fake_llm,
    }

    out = await judge_node(state)
    assert "verdicts" in out
    # Should have 3 verdicts (one filled in as missing for sub-question 2)
    assert len(out["verdicts"]) == 3
    v2 = [v for v in out["verdicts"] if v.sub_question_id == 2][0]
    assert v2.verdict == "missing"
    assert "unverified" in out["brief"].lower() or "timeout" in out["brief"].lower()
