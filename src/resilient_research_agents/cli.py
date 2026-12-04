import asyncio
import typer

app = typer.Typer()


@app.command()
def run(
    question: str,
    inject_failure: str = typer.Option(
        "", help="Force failure for a worker, e.g., '2' or '2,3'"
    ),
):
    """
    Execute the resilient research pipeline.
    """
    import os
    from .planner import create_plan
    from .graph import build_graph
    from .llm import LLM
    from langchain_anthropic import ChatAnthropic

    # Build injection map
    inject_map = {}
    if inject_failure:
        for idx in inject_failure.split(","):
            if idx.strip():
                inject_map[int(idx.strip())] = True

    async def invoke():
        llm = ChatAnthropic(
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            api_key=os.getenv("ANTHROPIC_API_KEY"),
        )
        # Note: search will be added in a later milestone
        # For now, we just use the graph
        graph = build_graph()
        initial_state = {
            "question": question,
            "llm": llm,
            "inject_failure_map": inject_map,
        }
        output = await graph.ainvoke(initial_state)
        # Print results
        verdicts = output.get("verdicts", [])
        for v in verdicts:
            typer.echo(f"Sub-question {v.sub_question_id}: {v.verdict.upper()} (confidence {v.confidence})")
        if output.get("brief"):
            typer.echo(f"\nBrief: {output['brief']}")

    asyncio.run(invoke())


if __name__ == "__main__":
    app()
