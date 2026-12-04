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
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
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

## Example Injected-Failure Run

```
Sub-question 1: PASS (confidence 1.0)
Sub-question 2: WEAK (confidence 0.5)  # fallback used
Sub-question 3: PASS (confidence 1.0)
```

## Observability

All node events are written as JSON lines under `runs/`. To view a readable timeline:

```bash
python scripts/timeline.py runs/20261204T103000.jsonl
```

## Testing

```bash
pytest -q
```

## Reproducing the Failure Demo

1. Run the CLI with `--inject-failure 2`.
2. Observe the fallback output and the judge's "WEAK" verdict.
3. Inspect the log file in `runs/` for the timeout and fallback events.
