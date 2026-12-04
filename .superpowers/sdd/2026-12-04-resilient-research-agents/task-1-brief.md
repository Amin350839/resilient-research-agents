### Task 1: Milestone 1: Scaffold + State Models

**Files:**
- Create: `src/resilient_research_agents/__init__.py`
- Create: `src/resilient_research_agents/models.py`
- Create: `src/resilient_research_agents/utils.py`
- Create: `src/resilient_research_agents/cli.py`
- Create: `tests/conftest.py` (common fixtures)
- Create: `pyproject.toml` (project metadata, dependencies, scripts)
- Create: `requirements.txt` (pinned versions)
- Create: `README.md` (placeholder)

**Interfaces:**
- `models.Plan`, `models.SubQuestion`, `models.WorkerResult`, `models.JudgeVerdict`
- `utils.log_event(event: dict) -> None`
- `utils.retry_async(coro, retries=2, backoff=1.5) -> Any`

- [ ] **Step 1: Write failing tests for models**
```python
def test_plan_model_requires_three_subquestions():
    from resilient_research_agents.models import Plan, SubQuestion
    plan = Plan(question="What is AI?", sub_questions=[])
    assert len(plan.sub_questions) == 3  # will fail until implementation
```

- [ ] **Step 2: Run test to verify it fails**
```bash
pytest tests/test_models.py::test_plan_model_requires_three_subquestions -q
```

- [ ] **Step 3: Implement minimal Pydantic models**
```python
# src/resilient_research_agents/models.py
from pydantic import BaseModel, Field
from typing import List

class SubQuestion(BaseModel):
    id: int
    question: str

class Plan(BaseModel):
    question: str
    sub_questions: List[SubQuestion] = Field(..., min_items=3, max_items=3)

class WorkerResult(BaseModel):
    sub_question_id: int
    findings: str
    sources: List[str]
    status: str  # "success", "fallback", "failed"

class JudgeVerdict(BaseModel):
    sub_question_id: int
    verdict: str  # "pass", "weak", "missing"
    confidence: float
    notes: str
```

- [ ] **Step 4: Run test to verify it passes**
```bash
pytest tests/test_models.py::test_plan_model_requires_three_subquestions -q
```

- [ ] **Step 5: Commit scaffold**
```bash
git add src/resilient_research_agents/ tests/ pyproject.toml requirements.txt README.md
git commit -m "chore: scaffold project and define core Pydantic models"
```
