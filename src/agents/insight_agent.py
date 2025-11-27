from typing import List, Dict, Any
import numpy as np
from .base_agent import BaseAgent, AgentResult
from src.utils.data_loader import DataBundle

class InsightAgent(BaseAgent):
    def __init__(self, roas_drop_pct: float, low_ctr_threshold: float, min_impressions: int) -> None:
        super().__init__(name="insight")
        self.roas_drop_pct = roas_drop_pct
        self.low_ctr_threshold = low_ctr_threshold
        self.min_impressions = min_impressions

    def run(self, bundle: DataBundle) -> AgentResult:
        hypotheses: List[Dict[str, Any]] = []
        by_date = bundle.by_date.sort_values("date")

        # ROAS trend hypotheses
        if len(by_date) > 1:
            roas = by_date["roas"].values
            dates = by_date["date"].dt.strftime("%Y-%m-%d").tolist()

            for i in range(1, len(roas)):
                prev, curr = roas[i - 1], roas[i]
                if prev <= 0:
                    continue
                drop = (prev - curr) / prev
                if drop >= self.roas_drop_pct:
                    hypotheses.append({
                        "id": f"roas_drop_{i}",
                        "type": "roas_drop",
                        "text": f"ROAS dropped by {drop:.0%} from {dates[i-1]} to {dates[i]}.",
                        "signals": {
                            "prev_roas": float(prev),
                            "curr_roas": float(curr),
                            "drop_pct": float(drop),
                            "prev_date": dates[i-1],
                            "curr_date": dates[i],
                        },
                        "initial_confidence": min(1.0, drop * 1.5),
                    })

        # Low CTR campaigns
        low_ctr_segments = bundle.by_campaign[
            (bundle.by_campaign["ctr"] < self.low_ctr_threshold)
            & (bundle.by_campaign["impressions"] >= self.min_impressions)
        ].copy()

        low_ctr_list: List[Dict[str, Any]] = []
        for _, row in low_ctr_segments.iterrows():
            low_ctr_list.append({
                "campaign_name": row["campaign_name"],
                "ctr": float(row["ctr"]),
                "impressions": int(row["impressions"]),
                "roas": float(row["roas"]),
            })

        if low_ctr_list:
            hypotheses.append({
                "id": "low_ctr_segments",
                "type": "low_ctr",
                "text": "Some campaigns show low CTR and may benefit from creative refresh.",
                "signals": {"segments": low_ctr_list},
                "initial_confidence": 0.9,
            })

        if not hypotheses:
            hypotheses.append({
                "id": "no_strong_signal",
                "type": "fallback",
                "text": "No strong ROAS drops or low CTR segments detected; performance appears stable in the sample.",
                "signals": {},
                "initial_confidence": 0.4,
            })

        return AgentResult(
            name=self.name,
            payload={
                "hypotheses": hypotheses,
            },
            info="Insight agent generated hypotheses",
        )
