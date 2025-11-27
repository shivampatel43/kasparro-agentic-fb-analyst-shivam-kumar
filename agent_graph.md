# Agent Graph – Kasparro Agentic FB Analyst

This file documents the **multi‑agent reasoning architecture** used to analyze
Facebook Ads performance and generate creative recommendations.

```text
+------------------+
|  User / CLI      |
|  Query           |
+--------+---------+
         |
         v
+------------------+
|  Planner Agent   |  <-- decomposes query into subtasks
+--------+---------+
         |
         v
+------------------+
|   Data Agent     |  <-- loads & summarizes dataset
+--------+---------+
         |
         v
+-------------------------+
|     Insight Agent       |  <-- generates hypotheses about ROAS & CTR
+------------+------------+
             |
             v
+-------------------------+
|     Evaluator Agent     |  <-- quantitatively validates hypotheses
+------------+------------+
             |
   +---------+----------+
   |                    |
   v                    v
+----------------+  +---------------------------+
|  Orchestrator  |  | Creative Agent            |
|  (Planner loop)|  | (low‑CTR improvements)    |
+--------+-------+  +------------+--------------+
         |                       |
         +-----------+-----------+
                     v
             +------------------------+
             | Reports & Logs         |
             | insights.json          |
             | creatives.json         |
             | report.md              |
             +------------------------+
```

---

## 1. Planner Agent

- Input: Raw user text, e.g., `"Analyze ROAS drop"`
- Output: Structured list of subtasks in JSON‑like dict form, such as:
  - `analyze_roas_trend`
  - `detect_roas_drop_intervals`
  - `find_low_ctr_segments`
  - `generate_creative_recommendations`

The Planner also specifies **which agents** should be invoked for each subtask.

---

## 2. Data Agent

- Loads CSV from path specified in `config/config.yaml`
- Performs basic cleaning and casting (dates, numeric fields)
- Produces compact **summaries** instead of the full dataset:
  - ROAS by day
  - CTR by day
  - Metrics by campaign and audience
- Returns a `DataBundle` object shared with other agents.

---

## 3. Insight Agent

- Uses the `DataBundle` from the Data Agent.
- Looks for patterns such as:
  - **ROAS drops** between consecutive periods
  - CTR declining while impressions stay high → possible audience fatigue
  - Spend increasing without matching revenue → possible inefficiency
- Produces a set of **hypotheses**, each with:
  - `id`
  - `text` description
  - `signals` (metrics or trends that triggered it)
  - `initial_confidence` (before evaluation)

---

## 4. Evaluator Agent (Planner–Evaluator Loop)

- Takes hypotheses from the Insight Agent plus the underlying data.
- Re‑computes quantitative evidence for each hypothesis:
  - % change in ROAS over a window
  - % change in CTR / impressions / purchases
  - segment‑level comparisons (e.g., audience, creative_type)
- Produces **validated hypotheses** with:
  - `final_confidence` (0–1)
  - structured `evidence` (numbers, stats)
- The Orchestrator can **loop back**:
  - If confidence < threshold → request refinement from Insight Agent
  - This implements the Planner–Evaluator feedback loop.

---

## 5. Creative Agent

- Focuses on **low‑CTR campaigns** (below `low_ctr_threshold` in config).
- Reads existing `creative_message`, `creative_type`, `audience_type`.
- Generates **new creative ideas** (headline, primary text, CTA) by:
  - Mirroring best‑performing messages in the dataset
  - Adding urgency / clarity / benefit‑driven angles in a rule‑based way
- Outputs are written to `reports/creatives.json`.

---

## 6. Orchestrator

- Central controller for the entire run (see `src/orchestrator/orchestrator.py`).
- Responsibilities:
  - Read config
  - Call Planner → Data → Insight → Evaluator → Creative agents
  - Manage Planner–Evaluator loop
  - Persist artefacts:
    - `reports/insights.json`
    - `reports/creatives.json`
    - `reports/report.md`
    - `logs/run_log.json`

---

## 7. Reflection & Retry Logic

- The system includes simple reflection:
  - If **no ROAS drop** is detected, a fallback hypothesis is generated.
  - If **no low‑CTR campaigns** match the threshold, the Creative Agent
    still returns general creative improvements.
- These behaviours are controlled by thresholds in `config/config.yaml`.
