from typing import Dict, Any
from .base_agent import BaseAgent, AgentResult

class PlannerAgent(BaseAgent):
    """Converts a natural language query into structured subtasks."""

    def __init__(self) -> None:
        super().__init__(name="planner")

    def run(self, query: str) -> AgentResult:
        q = query.lower()
        subtasks: list[Dict[str, Any]] = []

        # All flows start with data loading
        subtasks.append({"id": "load_data", "agent": "data"})

        if "roas" in q and ("drop" in q or "change" in q):
            subtasks.extend([
                {"id": "analyze_roas_trend", "agent": "insight"},
                {"id": "validate_roas_hypotheses", "agent": "evaluator"},
            ])

        if "ctr" in q or "creative" in q or "low ctr" in q:
            subtasks.append({"id": "detect_low_ctr", "agent": "insight"})
            subtasks.append({"id": "improve_creatives", "agent": "creative"})
        else:
            # default to also generating creatives for low CTR
            subtasks.append({"id": "detect_low_ctr", "agent": "insight"})
            subtasks.append({"id": "improve_creatives", "agent": "creative"})

        return AgentResult(
            name=self.name,
            payload={
                "query": query,
                "subtasks": subtasks,
            },
            info="Planner decomposed query into subtasks",
        )
