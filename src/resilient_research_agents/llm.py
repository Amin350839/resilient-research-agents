from typing import Protocol, Any, runtime_checkable

@runtime_checkable
class LLM(Protocol):
    async def ainvoke(self, prompt: str) -> Any:
        # returns an object with .content: str
        ...

@runtime_checkable
class Search(Protocol):
    def text(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        # returns {"title": str, "link": str, "snippet": str}
        ...
