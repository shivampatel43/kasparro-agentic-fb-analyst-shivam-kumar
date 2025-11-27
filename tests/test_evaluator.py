from src.agents.evaluator_agent import EvaluatorAgent
from src.utils.data_loader import DataBundle
import pandas as pd

def test_evaluator_roas_drop_basic():
    evaluator = EvaluatorAgent()
    hypotheses = [{
        "id": "roas_drop_1",
        "type": "roas_drop",
        "signals": {"prev_roas": 4.0, "curr_roas": 2.0, "drop_pct": 0.5},
        "initial_confidence": 0.5,
    }]
    dummy = DataBundle(
        raw=pd.DataFrame(),
        by_date=pd.DataFrame(),
        by_campaign=pd.DataFrame(),
        by_campaign_date=pd.DataFrame(),
    )
    result = evaluator.run(hypotheses, dummy)
    validated = result.payload["validated_hypotheses"]
    assert len(validated) == 1
    assert validated[0]["final_confidence"] >= 0.5
