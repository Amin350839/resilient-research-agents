import pytest
from resilient_research_agents.models import Plan, SubQuestion, WorkerResult


@pytest.fixture
def make_plan():
    def _make(question: str = "Artificial Intelligence", sub_questions: list[SubQuestion] | None = None) -> Plan:
        if sub_questions is None:
            sub_questions = [
                SubQuestion(id=1, question="What is AI?"),
                SubQuestion(id=2, question="How does AI work?"),
                SubQuestion(id=3, question="What are AI applications?"),
            ]
        return Plan(question=question, sub_questions=sub_questions)
    return _make


@pytest.fixture
def make_worker_result():
    def _make(sub_question_id: int = 1, status: str = "success", findings: str = "AI is a branch of computer science.", sources: list | None = None) -> WorkerResult:
        return WorkerResult(
            sub_question_id=sub_question_id,
            findings=findings,
            sources=sources or ["https://example.com/ai"],
            status=status
        )
    return _make
