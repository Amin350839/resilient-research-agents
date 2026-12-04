import json
from typing import Any, List

from pydantic import BaseModel, Field

from .models import JudgeVerdict, Plan, WorkerResult

JUDGE_PROMPT = """You are a research judge. Given the research plan and worker results, evaluate each sub-question's result.

Plan question: {question}

Sections:
{sections}

Return ONLY a JSON object with this structure (no markdown, no explanation):
{{
  "verdicts": [
    {{"sub_question_id": <int>, "verdict": "pass"|"weak"|"missing", "confidence": <float between 0 and 1>, "notes": "<short note>"}}
  ],
  "brief": "<synthesized brief that explicitly marks weak or missing sections>"
}}
"""


class JudgeOutput(BaseModel):
    verdicts: List[JudgeVerdict] = Field(default_factory=list)
    brief: str = ""


async def judge_node(state: Any) -> dict:
    """Judge node: review worker results against the plan, produce verdicts and brief."""
    plan: Plan = state["plan"]
    results = state.get("results", [])
    llm = state.get("llm")

    # Build a lookup of results by sub-question id.
    result_by_id = {}
    for r in results:
        if isinstance(r, Exception):
            continue
        result_by_id[getattr(r, "sub_question_id", None)] = r

    sections = []
    for sq in plan.sub_questions:
        res = result_by_id.get(sq.id)
        if res is None:
            # Check if there was an exception result for this id
            exc_result = None
            for r in results:
                if isinstance(r, Exception):
                    exc_result = r
            if exc_result is not None:
                section = f"Sub-question {sq.id}: {sq.question}\nResult: FAILED ({exc_result})"
            else:
                section = f"Sub-question {sq.id}: {sq.question}\nResult: NO RESULT"
        else:
            status = getattr(res, "status", "unknown")
            findings = getattr(res, "findings", "")
            sources = getattr(res, "sources", [])
            section = (
                f"Sub-question {sq.id}: {sq.question}\n"
                f"Findings: {findings}\n"
                f"Sources: {sources}\n"
                f"Status: {status}"
            )
        sections.append(section)

    prompt = JUDGE_PROMPT.format(question=plan.question, sections="\n\n".join(sections))
    response = await llm.ainvoke(prompt)
    content = getattr(response, "content", str(response))

    start = content.find("{")
    end = content.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Judge response does not contain a JSON object")
    try:
        data = json.loads(content[start : end + 1])
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse judge JSON: {e}")

    verdicts = [JudgeVerdict(**v) for v in data.get("verdicts", [])]
    brief = data.get("brief", "")

    # Ensure every sub-question has a verdict; fill missing ones as "missing".
    verdict_ids = {v.sub_question_id for v in verdicts}
    for sq in plan.sub_questions:
        if sq.id not in verdict_ids:
            verdicts.append(
                JudgeVerdict(
                    sub_question_id=sq.id,
                    verdict="missing",
                    confidence=0.0,
                    notes="no verdict returned by judge",
                )
            )

    return {"verdicts": verdicts, "brief": brief}
