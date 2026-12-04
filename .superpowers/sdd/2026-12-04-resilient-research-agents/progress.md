# SDD ledger — plan: docs/superpowers/plans/2026-12-04-resilient-research-agents.md

Preflight rulings:
- Ruling: pydantic v2 syntax (min_length/max_length) replaces the brief's v1 `min_items`/`max_items` — spec mandates Pydantic v2.
- Ruling: the brief's test `test_plan_model_requires_three_subquestions` was wrong; replaced with correct v2 validation tests (accept 3 / reject <3 / reject >3 / confidence bounds).
- Ruling: local interpreter is Python 3.14 (no 3.11 on PATH); code targets 3.11+, tests run on 3.14.
- Ruling: subagent claimed a commit but did not make one; controller verified files + 5/5 tests and committed as 13630d6.

Task 1: minor (deferred): conftest.py `make_worker_result(sub_question_id: int = 1)` — pytest fixtures cannot take default-value parameters; fixture will error if a test requests it with a value. Fix in Task 2.
Task 1: minor (deferred): pyproject has no [tool.setuptools] package discovery config; `pip install -e .` will not find src layout. Cosmetic until needed.
Task 2: pending (controller mis-stated completion earlier; no planner/worker files exist on disk — dispatch now, BASE 13630d6)
Task 1: complete (commits e49ae5b..13630d6, controller-reviewed after subagent missed commit)