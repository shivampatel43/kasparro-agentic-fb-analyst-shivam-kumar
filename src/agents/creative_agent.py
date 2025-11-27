from typing import List, Dict, Any
from .base_agent import BaseAgent, AgentResult
from src.utils.data_loader import DataBundle

class CreativeAgent(BaseAgent):
    """Generate new creative ideas for low‑CTR campaigns using simple rules."""

    def __init__(self, low_ctr_threshold: float, min_impressions: int) -> None:
        super().__init__(name="creative")
        self.low_ctr_threshold = low_ctr_threshold
        self.min_impressions = min_impressions

    def _build_recos_for_segment(self, row: Dict[str, Any]) -> List[Dict[str, Any]]:
        base_message = str(row.get("creative_message", "")) if "creative_message" in row else ""
        campaign = row.get("campaign_name", "Unknown Campaign")
        audience = row.get("audience_type", "broad audience")
        country = row.get("country", "your market")

        headline_1 = f"Refresh your look with {campaign}"
        text_1 = f"{base_message} Shop now and enjoy fast delivery in {country}."
        cta_1 = "Shop Now"

        headline_2 = f"Limited‑time offer for {audience}"
        text_2 = "Act today and get an exclusive deal before it ends."
        cta_2 = "Grab the Offer"

        headline_3 = f"Don't miss our bestsellers"
        text_3 = "See what customers love most and find your next favorite item."
        cta_3 = "View Bestsellers"

        return [
            {
                "campaign_name": campaign,
                "variant": 1,
                "headline": headline_1,
                "primary_text": text_1,
                "cta": cta_1,
                "rationale": "Adds clarity and benefit, keeps original message tone.",
            },
            {
                "campaign_name": campaign,
                "variant": 2,
                "headline": headline_2,
                "primary_text": text_2,
                "cta": cta_2,
                "rationale": "Adds urgency and audience specificity.",
            },
            {
                "campaign_name": campaign,
                "variant": 3,
                "headline": headline_3,
                "primary_text": text_3,
                "cta": cta_3,
                "rationale": "Uses social proof and discovery framing.",
            },
        ]

    def run(self, bundle: DataBundle) -> AgentResult:
        df = bundle.raw
        low_ctr_df = df[
            (df["ctr"] < self.low_ctr_threshold)
            & (df["impressions"] >= self.min_impressions)
        ].copy()

        recommendations: List[Dict[str, Any]] = []
        if low_ctr_df.empty:
            # Fallback: generic recommendations
            recommendations.append({
                "campaign_name": "generic",
                "variant": 1,
                "headline": "Make the value crystal clear",
                "primary_text": "Highlight 1–2 key benefits and what makes your product unique.",
                "cta": "Learn More",
                "rationale": "Generic fallback when no low‑CTR segments are detected.",
            })
        else:
            grouped = low_ctr_df.groupby("campaign_name").head(1)
            for _, row in grouped.iterrows():
                recos = self._build_recos_for_segment(row.to_dict())
                recommendations.extend(recos)

        return AgentResult(
            name=self.name,
            payload={"creative_recommendations": recommendations},
            info="Creative agent generated recommendations for low‑CTR campaigns",
        )
