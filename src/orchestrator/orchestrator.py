from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List
import os
import json
import random
import shutil
import numpy as np
import yaml

from src.utils.logger import JsonLogger
from src.utils.data_loader import DataBundle
from src.agents.planner_agent import PlannerAgent
from src.agents.data_agent import DataAgent
from src.agents.insight_agent import InsightAgent
from src.agents.evaluator_agent import EvaluatorAgent
from src.agents.creative_agent import CreativeAgent


@dataclass
class OrchestratorConfig:
    seed: int
    dataset_path: str
    logs_dir: str
    reports_dir: str
    roas_drop_pct: float
    low_ctr_threshold: float
    min_impressions: int
    top_n_hypotheses: int
    top_n_creatives: int


class Orchestrator:
    def __init__(self, config_path: str) -> None:
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        # Seed resolution: prefer explicit seed, fall back to random_seed
        seed = cfg.get("seed", cfg.get("random_seed", 42))

        # Dataset resolution: env var > config
        paths_cfg = cfg.get("paths", {})
        dataset_env = os.environ.get("DATA_CSV")
        if dataset_env:
            dataset_path = dataset_env
        else:
            # Optional compatibility with use_sample_data flag
            dataset_mode = cfg.get("dataset_mode", "sample")
            if "use_sample_data" in cfg:
                dataset_mode = "sample" if cfg.get("use_sample_data", True) else "full"

            if dataset_mode == "sample":
                dataset_path = paths_cfg.get("sample_dataset")
            else:
                dataset_path = paths_cfg.get("full_dataset")

        thresholds = cfg.get("thresholds", {})
        reporting = cfg.get("reporting", {})

        self.config = OrchestratorConfig(
            seed=seed,
            dataset_path=dataset_path,
            logs_dir=paths_cfg.get("logs_dir", "logs"),
            reports_dir=paths_cfg.get("reports_dir", "reports"),
            roas_drop_pct=thresholds.get("roas_drop_pct", 0.15),
            low_ctr_threshold=thresholds.get("low_ctr_threshold", 0.012),
            min_impressions=thresholds.get("min_impressions", 500),
            top_n_hypotheses=reporting.get("top_n_hypotheses", 5),
            top_n_creatives=reporting.get("top_n_creatives", 10),
        )

        random.seed(self.config.seed)
        np.random.seed(self.config.seed)

        os.makedirs(self.config.logs_dir, exist_ok=True)
        os.makedirs(self.config.reports_dir, exist_ok=True)
        os.makedirs(os.path.join(self.config.reports_dir, "observability"), exist_ok=True)

        self.logger = JsonLogger(os.path.join(self.config.logs_dir, "run_log.json"))

        # Agents
        self.planner = PlannerAgent()
        self.data_agent = DataAgent(self.config.dataset_path)
        self.insight_agent = InsightAgent(
            roas_drop_pct=self.config.roas_drop_pct,
            low_ctr_threshold=self.config.low_ctr_threshold,
            min_impressions=self.config.min_impressions,
        )
        self.evaluator = EvaluatorAgent()
        self.creative_agent = CreativeAgent(
            low_ctr_threshold=self.config.low_ctr_threshold,
            min_impressions=self.config.min_impressions,
        )

    def _write_json(self, name: str, payload: Dict[str, Any]) -> str:
        path = os.path.join(self.config.reports_dir, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)
        return path

    def _write_report_md(self, validated_hypotheses: List[Dict[str, Any]], creatives: List[Dict[str, Any]], query: str) -> str:
        path = os.path.join(self.config.reports_dir, "report.md")
        lines: List[str] = []
        lines.append("# Facebook Ads Performance Analysis\n")
        lines.append(f"**User query:** `{query}`\n")
        lines.append("## 1. Key Hypotheses about ROAS & CTR\n")
        if not validated_hypotheses:
            lines.append("No strong hypotheses generated from the dataset.\n")
        else:
            for h in validated_hypotheses[: self.config.top_n_hypotheses]:
                lines.append(f"- **{h.get('text', '')}** (confidence: {h.get('final_confidence', 0):.2f})")
                evidence = h.get("evidence", {})
                if evidence:
                    lines.append(f"  - Evidence: `{evidence}`")
            lines.append("")

        lines.append("## 2. Creative Recommendations for Low-CTR Campaigns\n")
        if not creatives:
            lines.append("No low-CTR campaigns detected; generic creative suggestions are recommended.\n")
        else:
            for c in creatives[: self.config.top_n_creatives]:
                lines.append(f"- **Campaign:** {c.get('campaign_name')} (variant {c.get('variant')})")
                lines.append(f"  - Headline: {c.get('headline')}")
                lines.append(f"  - Primary Text: {c.get('primary_text')}")
                lines.append(f"  - CTA: {c.get('cta')}")
                lines.append(f"  - Rationale: {c.get('rationale')}")
            lines.append("")

        lines.append("## 3. Next Steps for the Marketer\n")
        lines.append("- Prioritize testing creatives for the lowest-CTR, highest-spend campaigns.\n")
        lines.append("- Monitor ROAS and CTR after changes to validate which hypotheses hold.\n")
        lines.append("- Extend this prototype with LLM-powered agents for richer explanations.\n")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return path

    def run(self, query: str) -> Dict[str, Any]:
        self.logger.log("orchestrator_start", {"query": query})

        # 1) Plan
        plan_result = self.planner.run(query)
        subtasks = plan_result.payload["subtasks"]
        self.logger.log("planner_output", {"subtasks": subtasks})

        # 2) Data
        data_result = self.data_agent.run()
        bundle: DataBundle = data_result.payload["bundle"]
        self.logger.log("data_summary", data_result.payload["summary"])

        # 3) Insights
        insight_result = self.insight_agent.run(bundle)
        hypotheses = insight_result.payload["hypotheses"]
        self.logger.log("insights_generated", {"num_hypotheses": len(hypotheses)})

        # 4) Evaluation
        evaluator_result = self.evaluator.run(hypotheses, bundle)
        validated_hypotheses = evaluator_result.payload["validated_hypotheses"]
        self.logger.log("hypotheses_validated", {"num_validated": len(validated_hypotheses)})

        # 5) Creatives
        creative_result = self.creative_agent.run(bundle)
        creatives = creative_result.payload["creative_recommendations"]
        self.logger.log("creatives_generated", {"num_creatives": len(creatives)})

        # Persist artefacts
        insights_path = self._write_json("insights.json", {"hypotheses": validated_hypotheses})
        creatives_path = self._write_json("creatives.json", {"creatives": creatives})
        report_path = self._write_report_md(validated_hypotheses, creatives, query)

        # Copy logs for observability
        log_src = os.path.join(self.config.logs_dir, "run_log.json")
        observ_dir = os.path.join(self.config.reports_dir, "observability")
        os.makedirs(observ_dir, exist_ok=True)
        if os.path.exists(log_src):
            shutil.copy(log_src, os.path.join(observ_dir, "run_log.json"))

        self.logger.log("orchestrator_end", {
            "insights_path": insights_path,
            "creatives_path": creatives_path,
            "report_path": report_path,
        })

        return {
            "insights_path": insights_path,
            "creatives_path": creatives_path,
            "report_path": report_path,
        }
