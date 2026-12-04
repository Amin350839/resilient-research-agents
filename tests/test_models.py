from resilient_research_agents.models import Plan, SubQuestion, WorkerResult, JudgeVerdict
import pytest
from pydantic import ValidationError


def test_plan_accepts_exactly_three_subquestions(make_plan: Plan) -> None:
    assert len(make_plan.sub_questions) == 3


def test_plan_rejects_fewer_than_three_subquestions() -> None:
    sub_questions = [SubQuestion(id=1, question="q1")]
    with pytest.raises(ValidationError):
        Plan(question="test", sub_questions=sub_questions)


def test_plan_rejects_more_than_three_subquestions() -> None:
    sub_questions = [
        SubQuestion(id=1, question="q1"),
        SubQuestion(id=2, question="q2"),
        SubQuestion(id=3, question="q3"),
        SubQuestion(id=4, question="q4"),
    ]
    with pytest.raises(ValidationError):
        Plan(question="test", sub_questions=sub_questions)


def test_worker_result_constructs(make_worker_result: WorkerResult) -> None:
    assert make_worker_result.sub_question_id == 1
    assert make_worker_result.findings
    assert make_worker_result.sources
    assert make_worker_result.status in ("success", "fallback", "failed")


def test_judge_verdict_confidence_bounds() -> None:
    # Valid confidence
    JudgeVerdict(sub_question_id=1, verdict="pass", confidence=0.5, notes="")
    # Lower bound
    JudgeVerdict(sub_question_id=1, verdict="pass", confidence=0.0, notes="")
    # Upper bound
    JudgeVerdict(sub_question_id=1, verdict="pass", confidence=1.0, notes="")
    # Below lower bound (should raise)
    with pytest.raises(ValidationError):
        JudgeVerdict(sub_question_id=1, verdict="pass", confidence=-0.1, notes="")
    # Above upper bound (should raise)
    with pytest.raises(ValidationError):
        JudgeVerdict(sub_question_id=1, verdict="pass", confidence=1.1, notes="")
