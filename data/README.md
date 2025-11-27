# Data Folder

This folder contains datasets for the Kasparro Agentic Facebook Analyst assignment.

- `sample_facebook_ads.csv` – small synthetic sample used by default for quick runs.
- `synthetic_fb_ads_undergarments.csv` – full synthetic undergarments brand dataset
  (mirrors the assignment file). You can point to it using the `DATA_CSV` env var
  or by switching `dataset_mode` / `use_sample_data` in `config/config.yaml`.

Common columns (non-exhaustive):

- `campaign_name`
- `adset_name`
- `date`
- `spend`
- `impressions`
- `clicks`
- `ctr`
- `purchases`
- `revenue`
- `roas`
- `creative_type`
- `creative_message`
- `audience_type`
- `platform`
- `country`
