from typing import List, Dict, Any
import math
from .base_agent import BaseAgent, AgentResult
from src.utils.data_loader import DataBundle

class EvaluatorAgent(BaseAgent):
    """Validates hypotheses with simple quantitative checks."""

    def __init__(self) -> None:
        super().__init__(name="evaluator")

    def _evaluate_roas_drop(self, h: Dict[str, Any], bundle: DataBundle) -> Dict[str, Any]:
        signals = h.get("signals", {})
        prev_roas = signals.get("prev_roas", 0.0)
        curr_roas = signals.get("curr_roas", 0.0)
        drop_pct = signals.get("drop_pct", 0.0)
        # Confidence is monotonic in drop size but capped
        conf = min(1.0, 0.5 + drop_pct)
        evidence = {
            "prev_roas": prev_roas,
            "curr_roas": curr_roas,
            "drop_pct": drop_pct,
        }
        return {**h, "final_confidence": conf, "evidence": evidence}

    def _evaluate_low_ctr(self, h: Dict[str, Any], bundle: DataBundle) -> Dict[str, Any]:
        segments = h.get("signals", {}).get("segments", [])
        if not segments:
            return {**h, "final_confidence": 0.3, "evidence": {"reason": "no segments"}}
        avg_ctr = sum(s["ctr"] for s in segments) / len(segments)
        evidence = {
            "num_segments": len(segments),
            "avg_ctr_segments": avg_ctr,
        }
        conf = 0.7 if avg_ctr < 0.01 else 0.5
        return {**h, "final_confidence": conf, "evidence": evidence}

    def run(self, hypotheses: List[Dict[str, Any]], bundle: DataBundle) -> AgentResult:
        validated: List[Dict[str, Any]] = []
        for h in hypotheses:
            h_type = h.get("type")
            if h_type == "roas_drop":
                validated.append(self._evaluate_roas_drop(h, bundle))
            elif h_type == "low_ctr":
                validated.append(self._evaluate_low_ctr(h, bundle))
            else:
                h["final_confidence"] = h.get("initial_confidence", 0.5)
                h["evidence"] = {"note": "fallback hypothesis"}
                validated.append(h)
        return AgentResult(
            name=self.name,
            payload={"validated_hypotheses": validated},
            info="Evaluator validated hypotheses quantitatively",
        )
