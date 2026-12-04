from pydantic import BaseModel, Field
from typing import List


class SubQuestion(BaseModel):
    id: int
    question: str


class Plan(BaseModel):
    question: str
    sub_questions: List[SubQuestion] = Field(
        ...,
        min_length=3,
        max_length=3,
    )


class WorkerResult(BaseModel):
    sub_question_id: int
    findings: str
    sources: List[str]
    status: str  # "success", "fallback", "failed"


class JudgeVerdict(BaseModel):
    sub_question_id: int
    verdict: str  # "pass", "weak", "missing"
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
    )
    notes: str
