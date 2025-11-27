from dataclasses import asdict
from .base_agent import BaseAgent, AgentResult
from src.utils.data_loader import load_and_summarize, DataBundle

class DataAgent(BaseAgent):
    def __init__(self, dataset_path: str) -> None:
        super().__init__(name="data")
        self.dataset_path = dataset_path

    def run(self) -> AgentResult:
        bundle: DataBundle = load_and_summarize(self.dataset_path)
        return AgentResult(
            name=self.name,
            payload={
                "dataset_path": self.dataset_path,
                "summary": {
                    "by_date_rows": len(bundle.by_date),
                    "by_campaign_rows": len(bundle.by_campaign),
                    "by_campaign_date_rows": len(bundle.by_campaign_date),
                },
                "bundle": bundle,
            },
            info="Data loaded and summarized",
        )
