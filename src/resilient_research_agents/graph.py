import operator
from typing import Annotated, Any, NotRequired, TypedDict, List
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from .models import Plan, SubQuestion, WorkerResult
from .planner import create_plan
from .worker import run
from .judge import judge_node


class ResearchState(TypedDict, total=False):
    question: str
    plan: NotRequired[Plan]
    sub_question: NotRequired[SubQuestion]
    llm: NotRequired[Any]
    search: NotRequired[Any]
    inject_failure_map: NotRequired[dict[int, bool]]
    worker_results: Annotated[List[WorkerResult], operator.add]
    results: NotRequired[List[WorkerResult]]
    verdicts: NotRequired[List[Any]]
    brief: NotRequired[str]


async def planner_node(state: ResearchState) -> dict:
    """Planner node that generates a research plan."""
    llm = state.get("llm")
    plan = await create_plan(state["question"], llm=llm)
    return {"plan": plan}


async def dispatch_workers(state: ResearchState) -> List[Send]:
    """Fan-out node using LangGraph Send API to launch parallel workers."""
    plan = state["plan"]
    llm = state.get("llm")
    search = state.get("search")
    inject_map = state.get("inject_failure_map", {})
    return [
        Send(
            "worker",
            {
                "sub_question": sq,
                "llm": llm,
                "search": search,
                "inject_failure": inject_map.get(sq.id, False),
            },
        )
        for sq in plan.sub_questions
    ]


async def worker_node(payload: dict) -> dict:
    """Worker node that processes a single sub-question."""
    sq = payload["sub_question"]
    llm = payload.get("llm")
    search = payload.get("search")
    inject_failure = payload.get("inject_failure", False)
    result = await run(sq, llm=llm, search=search, inject_failure=inject_failure)
    return {"worker_results": [result]}


async def collect_node(state: ResearchState) -> dict:
    """Collect node that sorts results by sub-question ID."""
    results = state.get("worker_results", [])
    sorted_results = sorted(results, key=lambda r: r.sub_question_id)
    return {"results": sorted_results}


def build_graph():
    """Builds and compiles the LangGraph research pipeline."""
    g = StateGraph(ResearchState)
    g.add_node("planner", planner_node)
    g.add_node("worker", worker_node)
    g.add_node("collect", collect_node)
    g.add_node("judge", judge_node)

    g.add_edge(START, "planner")
    g.add_conditional_edges("planner", dispatch_workers)
    g.add_edge("worker", "collect")
    g.add_edge("collect", "judge")
    g.add_edge("judge", END)

    return g.compile()
