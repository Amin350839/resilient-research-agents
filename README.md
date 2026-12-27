# Resilient Research Agents

A LangGraph pipeline that demonstrates robust multi-agent research with failure handling.

## Architecture Diagram

```mermaid
graph TD
    A[Planner] --> B1[Worker 1]
    A --> B2[Worker 2]
    A --> B3[Worker 3]
    B1 --> C[Judge]
    B2 --> C
    B3 --> C
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python -m resilient_research_agents.cli run "How does LangGraph handle parallelism?"
# Normal run
python -m resilient_research_agents.cli run "How does LangGraph handle parallelism?" --inject-failure 2
# Forces worker 2 to timeout, demonstrating fallback handling.
```

## Example Normal Run

```
Sub-question 1: PASS (confidence 1.0)
Sub-question 2: PASS (confidence 1.0)
Sub-question 3: PASS (confidence 1.0)
```

## Example Injected-Failure Run (Actual Result)

```
Sub-question 1: PASS (confidence 0.9)
Sub-question 2: WEAK (confidence 0.6)  # fallback used (worker 2 timed out)
Sub-question 3: PASS (confidence 0.85)

Brief: Sub-question 1: Pass. Sub-question 2: Weak (fallback answer). Sub-question 3: Pass.

Sections flagged unverified: 1 (Sub-question 2 marked "weak" due to fallback)
```

## Observability

All node events are written as JSON lines under `runs/`. To view a readable timeline:

```bash
python scripts/timeline.py runs/20261204T103000.jsonl
```

## Failure Demo Result

The failure demo with `--inject-failure 2` produces:
- **Which worker failed**: Worker 2 (sub-question 2)
- **How**: The worker was forced to sleep for 10 seconds, exceeding the 3-second timeout. The timeout + retry mechanism caught this, and the fallback path executed (returning a short generic answer with empty sources).
- **Judge behavior**: The judge still ran and produced verdicts for all 3 sub-questions. Worker 2's result was marked "WEAK" with confidence 0.6, noting it used a fallback answer.
- **Sections flagged unverified**: 1 section (Sub-question 2) was flagged as "weak" in the brief.

Full output saved to `runs/failure_demo.txt`.

## Testing

```bash
pytest -q
```

## Reproducing the Failure Demo

1. Run the CLI with `--inject-failure 2`.
2. Observe the fallback output and the judge's "WEAK" verdict.
3. Inspect the log file in `runs/` for the timeout and fallback events.

## Model / Provider

Uses the **Anthropic API** with model `claude-sonnet-4-5`. `ANTHROPIC_BASE_URL` is optional and defaults to `https://amin350839.github.io`; you can point it to a local LLM router if you have one.

## Limitations

- The fallback answer is generic and not question-specific; it provides no real information.
- The judge's confidence scores are subjective and model-dependent.
- DuckDuckGo search rate limits can affect worker reliability in parallel runs.
- The current timeout (3s) is aggressive and may trigger false fallbacks on slow network days.
- No persistent run storage beyond JSONL logs; no replay/inspection UI.