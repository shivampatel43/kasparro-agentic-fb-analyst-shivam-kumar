from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class AgentResult:
    name: str
    payload: Dict[str, Any]
    info: str | None = None

class BaseAgent:
    def __init__(self, name: str):
        self.name = name

    def run(self, *args, **kwargs) -> AgentResult:  # pragma: no cover - to be overridden
        raise NotImplementedError
