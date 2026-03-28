"""Human-readable explanation helpers."""

from __future__ import annotations

import pandas as pd


def score_breakdown_table(match_row: pd.Series) -> pd.DataFrame:
    labels = {
        "topic_relevance": "Topic relevance",
        "role_fit": "Role fit",
        "geographic_proximity": "Geographic proximity",
        "calendar_fit": "Calendar fit",
        "historical_conversion_proxy": "Historical conversion proxy",
        "student_interest_signal": "Student interest signal",
    }
    rows = []
    for key, label in labels.items():
        rows.append({"Factor": label, "Score": match_row[key]})
    return pd.DataFrame(rows)


def narrative_summary(opportunity: pd.Series, match_row: pd.Series, detail: dict) -> str:
    reasons = detail.get("reasons", [])
    risks = detail.get("risks", [])
    reason_text = "; ".join(reasons) if reasons else "this person looks like a balanced fit overall"
    risk_text = "; ".join(risks) if risks else "no major concerns were flagged"
    return (
        f'{match_row["name"]} looks like a strong option for "{opportunity["name"]}" with a score of '
        f'{match_row["overall_score"]:.1f}/100. Why: {reason_text}. Watch-out: {risk_text}.'
    )
