"""Simulated pipeline and analytics helpers for the dashboard."""

from __future__ import annotations

import pandas as pd


PIPELINE_STAGES = [
    "Campus engagement",
    "IA event attendee",
    "Mentee",
    "Student member",
    "Young professional",
    "Corporate member",
]


def pipeline_funnel(opportunities_df: pd.DataFrame) -> pd.DataFrame:
    base = max(80, int(opportunities_df["size_proxy"].sum() * 0.18))
    drop_rates = [1.0, 0.58, 0.36, 0.2, 0.09, 0.04]
    return pd.DataFrame(
        {
            "Stage": PIPELINE_STAGES,
            "Count": [int(base * rate) for rate in drop_rates],
        }
    )


def volunteer_utilization(matches_df: pd.DataFrame) -> pd.DataFrame:
    top = matches_df.head(8).copy()
    top["Projected utilization"] = (top["overall_score"] * 0.72).round(1)
    return top[["name", "Projected utilization"]]


def volunteer_utilization_by_region(matches_df: pd.DataFrame) -> pd.DataFrame:
    df = matches_df.copy()
    df["Projected utilization"] = (df["overall_score"] * 0.72).round(1)
    return (
        df.groupby("metro_region", as_index=False)["Projected utilization"]
        .mean()
        .sort_values("Projected utilization", ascending=False)
        .rename(columns={"metro_region": "region"})
    )


def opportunities_by_type(opportunities_df: pd.DataFrame) -> pd.DataFrame:
    return opportunities_df.groupby(["source_type", "category"], as_index=False).size().rename(columns={"size": "count"})


def regional_distribution(opportunities_df: pd.DataFrame) -> pd.DataFrame:
    return opportunities_df.groupby("region", as_index=False).size().rename(columns={"size": "count"}).sort_values("count", ascending=False)


def scorecard(opportunities_df: pd.DataFrame, matches_df: pd.DataFrame) -> dict:
    return {
        "total_opportunities": int(len(opportunities_df)),
        "avg_match_quality": round(matches_df.head(5)["overall_score"].mean(), 1),
        "engagement_depth_proxy": round(opportunities_df["student_interest_signal"].mean() * 100, 1),
        "pipeline_conversion_proxy": round(opportunities_df["conversion_proxy"].mean() * 100, 1),
        "largest_drop_off": "Campus engagement -> IA event attendee",
    }


def strongest_opportunity_types(opportunities_df: pd.DataFrame) -> pd.DataFrame:
    grouped = opportunities_df.groupby("category", as_index=False).agg(
        avg_conversion_proxy=("conversion_proxy", "mean"),
        avg_interest=("student_interest_signal", "mean"),
        count=("name", "count"),
    )
    grouped["strength_score"] = ((grouped["avg_conversion_proxy"] * 0.6) + (grouped["avg_interest"] * 0.4)) * 100
    return grouped.sort_values("strength_score", ascending=False)


def conversion_proxy_view(opportunities_df: pd.DataFrame) -> pd.DataFrame:
    df = opportunities_df[["name", "source_type", "conversion_proxy", "student_interest_signal"]].copy()
    df["conversion_proxy"] = (df["conversion_proxy"] * 100).round(1)
    df["student_interest_signal"] = (df["student_interest_signal"] * 100).round(1)
    return df.sort_values("conversion_proxy", ascending=False).head(12)
