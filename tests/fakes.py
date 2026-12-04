from typing import Any, List, Optional
import asyncio

class FakeLLM:
    def __init__(self, payload: str = '["What is AI?", "How does AI work?", "What are AI applications?"]', worker_payload: str = 'LangGraph is a framework for building multi-agent workflows.', judge_payload: str = '{"verdicts": [], "brief": ""}', active: int = 0, peak: int = 0):
        self.payload = payload
        self.worker_payload = worker_payload
        self.judge_payload = judge_payload
        self.active = active
        self.peak = peak
        self.calls: List[str] = []

    async def ainvoke(self, prompt: str) -> Any:
        self.calls.append(prompt)
        # Planner detection: contains "JSON array of exactly 3"
        if "JSON array of exactly 3" in prompt:
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0.02)
            self.active -= 1
            return type('obj', (object,), {'content': self.payload})
        # Judge detection: contains "research judge" or "verdicts"
        elif "research judge" in prompt.lower() or "verdicts" in prompt.lower():
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0.02)
            self.active -= 1
            return type('obj', (object,), {'content': self.judge_payload})
        else:
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0.02)
            self.active -= 1
            return type('obj', (object,), {'content': self.worker_payload})


class FakeSearch:
    def __init__(self, results: List[dict] = None):
        self.results = results or [{"title": "t1", "link": "https://ex.com/1", "snippet": "s1"}, {"title": "t2", "link": "https://ex.com/2", "snippet": "s2"}, {"title": "t3", "link": "https://ex.com/3", "snippet": "s3"}]
    def text(self, query: str, max_results: int = 5) -> List[dict]:
        return self.results[:max_results]
