from typing import Iterator
import pytest
from resilient_research_agents.models import Plan, SubQuestion, WorkerResult


@pytest.fixture
def make_plan() -> Iterator[Plan]:
    # Fixture to create a Plan instance with 3 sub-questions
    sub_questions = [
        SubQuestion(id=1, question="What is AI?"),
        SubQuestion(id=2, question="How does AI work?"),
        SubQuestion(id=3, question="What are AI applications?"),
    ]
    plan = Plan(question="Artificial Intelligence", sub_questions=sub_questions)
    yield plan


@pytest.fixture
def make_worker_result(sub_question_id: int = 1) -> Iterator[WorkerResult]:
    # Fixture to create a WorkerResult instance
    worker_result = WorkerResult(
        sub_question_id=sub_question_id,
        findings="AI is a branch of computer science.",
        sources=["https://example.com/ai"],
        status="success",
    )
    yield worker_result
