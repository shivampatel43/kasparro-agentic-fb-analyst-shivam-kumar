# Kasparro — Agentic Facebook Performance Analyst

Author: **Shivam Kumar (12211832)**  
Repo: `kasparro-agentic-fb-analyst-shivam-kumar`

This repository implements an **agentic, multi-step Facebook Ads performance analyst**.
It analyses a synthetic undergarments brand dataset, detects **ROAS changes**, evaluates
hypotheses, and suggests **creative improvements for low-CTR campaigns**.

---

# Kasparro Evaluator Checklist (Mapping)

- [x] Repo name format is correct
- [x] README has quick start + exact commands
- [x] Config file exists (thresholds, seeds, dataset toggle)
- [x] Agents separated with clear I/O
- [x] Prompts stored as markdown files in `prompts/`
- [x] `reports/` contains `report.md`, `insights.json`, `creatives.json`
- [x] `logs/` and `reports/observability/` contain JSON logs
- [x] `tests/` contains evaluator test
- [ ] v1.0 release tag (to be created on GitHub)
- [ ] PR self-review (to be created on GitHub)

---

## Quick Start

```bash
python -V  # should be >= 3.10

# Create & activate virtual env
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run main entrypoint (src wrapper)
python src/run.py "Analyze ROAS drop in last 7 days"
```

You can also run from project root with:

```bash
python run.py "Analyze ROAS drop"
```

Both commands go through the same Orchestrator and pipelines.

---

## Data

- The assignment’s full synthetic dataset is expected at:
  - `synthetic_fb_ads_undergarments.csv`
- This project supports two modes:

1. **Full dataset via environment variable** (recommended for assignment):

   ```bash
   set DATA_CSV=path\to\synthetic_fb_ads_undergarments.csv   # Windows
   # or
   export DATA_CSV=/path/to/synthetic_fb_ads_undergarments.csv # macOS / Linux

   python src/run.py "Analyze ROAS drop in last 7 days"
   ```

2. **Bundled sample dataset** (offline, easy to run)

   - A small synthetic dataset is committed at:
     - `data/sample_facebook_ads.csv`
   - Controlled by `dataset_mode` / `use_sample_data` in `config/config.yaml`.

See `data/README.md` for column descriptions.

---

## Config

All configuration is in `config/config.yaml`. Example:

```yaml
python: "3.10"
random_seed: 42
confidence_min: 0.6
use_sample_data: true

seed: 42
dataset_mode: sample   # 'sample' or 'full'

paths:
  sample_dataset: data/sample_facebook_ads.csv
  full_dataset: data/synthetic_fb_ads_undergarments.csv
  logs_dir: logs
  reports_dir: reports

thresholds:
  roas_drop_pct: 0.15
  low_ctr_threshold: 0.012
  min_impressions: 500

reporting:
  top_n_hypotheses: 5
  top_n_creatives: 10
```

The Orchestrator resolves the dataset in this order:

1. If `DATA_CSV` environment variable is set → use that path.
2. Else, if `use_sample_data: true` or `dataset_mode: sample` → use `paths.sample_dataset`.
3. Else → use `paths.full_dataset`.

---

## Repo Map

```text
kasparro-agentic-fb-analyst-shivam-kumar/
├── README.md
├── agent_graph.md
├── run.py                 # root entrypoint
├── requirements.txt
├── Makefile
├── run.sh
├── config/
│   └── config.yaml
├── src/
│   ├── run.py             # src entrypoint (for assignment)
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py
│   │   ├── planner_agent.py
│   │   ├── data_agent.py
│   │   ├── insight_agent.py
│   │   ├── evaluator_agent.py
│   │   └── creative_agent.py
│   ├── orchestrator/
│   │   ├── __init__.py
│   │   └── orchestrator.py
│   └── utils/
│       ├── __init__.py
│       ├── logger.py
│       └── data_loader.py
├── prompts/
│   ├── planner_prompt.md
│   ├── insight_prompt.md
│   ├── evaluator_prompt.md
│   └── creative_prompt.md
├── data/
│   ├── README.md
│   ├── sample_facebook_ads.csv
│   └── synthetic_fb_ads_undergarments.csv
├── logs/
│   └── run_log.json
├── reports/
│   ├── insights.json
│   ├── creatives.json
│   ├── report.md
│   └── observability/
│       └── run_log.json
└── tests/
    ├── __init__.py
    └── test_evaluator.py
```

---

## Run (Makefile)

```bash
make run
```

This is equivalent to:

```bash
python run.py "Analyze ROAS drop"
```

---

## Outputs

After a successful run you will find:

- `reports/report.md` — human-readable summary
- `reports/insights.json` — structured hypotheses + evidence
- `reports/creatives.json` — creative variants for low-CTR campaigns
- `logs/run_log.json` and `reports/observability/run_log.json` — JSON traces for analysis

---

## Observability

The system writes structured logs as JSON:

- Primary logs: `logs/run_log.json`
- A copy for the evaluator: `reports/observability/run_log.json`

These JSON logs can be used as lightweight replacements for Langfuse evidence.

---

## Tests

Basic evaluator tests live in `tests/test_evaluator.py`.

```bash
pytest
# or
python -m pytest
```

You can attach a screenshot of passing tests in your submission.

---

## Release & Self‑Review (for GitHub)

When pushing this to GitHub:

1. Create a **tag** for the evaluated version:
   ```bash
   git tag v1.0
   git push origin v1.0
   ```
2. Open a PR titled: `Kasparro – Agentic FB Analyst (v1.0)`
3. In the PR description, include a short self‑review:
   - Design overview
   - Tradeoffs (rule‑based vs LLM agents, sample vs full data)
   - Limitations & future work

These GitHub steps are **not required to run the code locally** but match the
internal checklist you were given.
