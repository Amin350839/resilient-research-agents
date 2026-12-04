import json
import os

from langchain_anthropic import ChatAnthropic
from resilient_research_agents.models import Plan, SubQuestion
from resilient_research_agents.llm import LLM


PLAN_PROMPT = """Given the following research question, answer with ONLY a JSON array of exactly 3 short research sub-questions that together fully answer the user's question. Do not include any explanation or markdown.

Question: {question}

Your response must be a valid JSON array of 3 strings, e.g. ["Sub-question 1", "Sub-question 2", "Sub-question 3"]
"""


def build_llm() -> ChatAnthropic:
    """Lazily construct a ChatAnthropic instance using environment variable CLAUDE_MODEL or default to claude-sonnet-4-20250514."""
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-20250514")
    return ChatAnthropic(model_name=model)


async def create_plan(question: str, llm: LLM | None = None) -> Plan:
    """
    Generate a Plan with exactly 3 sub-questions for the given research question.
    
    Args:
        question: The research question to decompose into 3 sub-questions
        llm: An optional LLM object that implements the LLM protocol
        
    Returns:
        A Plan instance with the original question and 3 SubQuestion instances
        
    Raises:
        ValueError: If the LLM response is not a valid JSON array of exactly 3 non-empty strings
    """
    if llm is None:
        llm = build_llm()
    
    prompt = PLAN_PROMPT.format(question=question)
    response = await llm.ainvoke(prompt)
    content = response.content
    
    # Extract JSON array - tolerate markdown code fences
    # Find first [ and last ]
    start = content.find("[")
    end = content.rfind("]")
    
    if start == -1 or end == -1:
        raise ValueError(f"Planner response does not contain a JSON array: {content!r}")
    
    json_str = content[start:end+1]
    
    try:
        arr = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON array from planner response: {e}")
    
    # Validate array length
    if len(arr) != 3:
        raise ValueError(f"Expected exactly 3 sub-questions, got {len(arr)}")
    
    # Validate each item is a non-empty string
    for i, item in enumerate(arr):
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"Sub-question at index {i} is not a non-empty string: {item!r}")
    
    sub_questions = [
        SubQuestion(id=i+1, question=q) for i, q in enumerate(arr)
    ]
    
    return Plan(question=question, sub_questions=sub_questions)
