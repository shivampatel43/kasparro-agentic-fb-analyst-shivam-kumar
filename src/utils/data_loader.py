from dataclasses import dataclass
from typing import Dict, Any
import pandas as pd

@dataclass
class DataBundle:
    raw: pd.DataFrame
    by_date: pd.DataFrame
    by_campaign: pd.DataFrame
    by_campaign_date: pd.DataFrame

def load_and_summarize(path: str) -> DataBundle:
    df = pd.read_csv(path)
    # Basic casting
    df["date"] = pd.to_datetime(df["date"])
    numeric_cols = ["spend", "impressions", "clicks", "ctr",
                    "purchases", "revenue", "roas"]
    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["roas"])

    by_date = (
        df.groupby("date", as_index=False)[numeric_cols]
        .sum()
    )
    # recompute ctr, roas at aggregated level
    by_date["ctr"] = by_date["clicks"] / by_date["impressions"].replace(0, 1)
    by_date["roas"] = by_date["revenue"] / by_date["spend"].replace(0, 1)

    by_campaign = (
        df.groupby("campaign_name", as_index=False)[numeric_cols]
        .sum()
    )
    by_campaign["ctr"] = by_campaign["clicks"] / by_campaign["impressions"].replace(0, 1)
    by_campaign["roas"] = by_campaign["revenue"] / by_campaign["spend"].replace(0, 1)

    by_campaign_date = (
        df.groupby(["campaign_name", "date"], as_index=False)[numeric_cols]
        .sum()
    )
    by_campaign_date["ctr"] = by_campaign_date["clicks"] / by_campaign_date["impressions"].replace(0, 1)
    by_campaign_date["roas"] = by_campaign_date["revenue"] / by_campaign_date["spend"].replace(0, 1)

    return DataBundle(
        raw=df,
        by_date=by_date,
        by_campaign=by_campaign,
        by_campaign_date=by_campaign_date,
    )
