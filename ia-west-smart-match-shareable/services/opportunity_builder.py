"""Standardize course and campus event opportunities into one model."""

from __future__ import annotations

from typing import Optional

import pandas as pd

from utils.text import clean_text, split_semistructured


def _best_region_for_text(text: str, calendar_df: pd.DataFrame) -> tuple[str, Optional[pd.Timestamp], str]:
    text_lower = clean_text(text).lower()
    if any(term in text_lower for term in ["cal poly pomona", "cpp", "pomona"]):
        la_rows = calendar_df[calendar_df["region"].str.contains("Los Angeles", case=False, na=False)]
        if not la_rows.empty:
            row = la_rows.iloc[0]
            return row["region"], row["ia_event_date"], row["suggested_lecture_window"]
    best_row = None
    best_score = -1
    for _, row in calendar_df.iterrows():
        score = 0
        region = clean_text(row["region"])
        if region and region.lower() in text_lower:
            score += 3
        for university in row.get("nearby_universities_list", []):
            if university.lower() in text_lower:
                score += 2
        for course_tag in row.get("course_alignment_list", []):
            if course_tag.lower() in text_lower:
                score += 1
        if score > best_score:
            best_score = score
            best_row = row

    if best_row is None:
        fallback = calendar_df.iloc[0]
        return fallback["region"], fallback["ia_event_date"], fallback["suggested_lecture_window"]
    return best_row["region"], best_row["ia_event_date"], best_row["suggested_lecture_window"]


def build_unified_opportunities(courses_df: pd.DataFrame, events_df: pd.DataFrame, calendar_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for index, row in events_df.iterrows():
        context_text = " ".join(
            [
                row["event_program"],
                row["category"],
                row["host_unit"],
                row["primary_audience"],
                row["volunteer_roles_fit"],
                row["public_url"],
            ]
        )
        region, aligned_date, lecture_window = _best_region_for_text(context_text, calendar_df)
        roles = split_semistructured(row["volunteer_roles_fit"])
        rows.append(
            {
                "opportunity_id": f"event-{index+1}",
                "source_type": "Campus event",
                "name": row["event_program"],
                "category": row["category"],
                "host": row["host_unit"],
                "audience": row["primary_audience"],
                "roles": roles,
                "region": region,
                "date_hint": aligned_date,
                "date_label": lecture_window or row["recurrence_typical"],
                "mode": "In-person / mixed",
                "size_proxy": 60,
                "student_interest_signal": min(1.0, 0.5 + 0.08 * len(roles)),
                "conversion_proxy": 0.58 if "students" in row["primary_audience"].lower() else 0.5,
                "contact_name": row.get("contact_name", row.get("point_s_of_contact_published", "")),
                "contact_channel": row.get("contact_channel", row.get("contact_email_phone_published", "")),
                "url": row["public_url"],
                "description": context_text,
                "fit_label": "High visibility",
            }
        )

    for index, row in courses_df.iterrows():
        context_text = " ".join(
            [
                row["title"],
                row["course"],
                row["instructor"],
                row["guest_lecture_fit"],
                row["mode"],
            ]
        )
        region, aligned_date, lecture_window = _best_region_for_text(context_text + " Cal Poly Pomona", calendar_df)
        rows.append(
            {
                "opportunity_id": f"course-{index+1}",
                "source_type": "Course",
                "name": f'{row["course"]} - {row["title"]}',
                "category": "Guest lecture",
                "host": row["instructor"],
                "audience": "CPP students",
                "roles": ["Guest speaker", "Mentor"] if row["guest_lecture_fit"] != "Low" else ["Guest speaker"],
                "region": "Los Angeles",
                "date_hint": aligned_date,
                "date_label": f'{row["days"]} {row["start_time"]}-{row["end_time"]} | {lecture_window}',
                "mode": row["mode"],
                "size_proxy": int(row["enrl_cap"]),
                "student_interest_signal": min(1.0, 0.3 + row["guest_lecture_fit_score"] * 0.55 + min(0.2, row["enrl_cap"] / 250)),
                "conversion_proxy": 0.64 if row["guest_lecture_fit"] == "High" else 0.48,
                "contact_name": row["instructor"],
                "contact_channel": "Faculty outreach via department coordination",
                "url": "",
                "description": context_text,
                "fit_label": row["guest_lecture_fit"],
            }
        )

    df = pd.DataFrame(rows)
    df["date_hint"] = pd.to_datetime(df["date_hint"], errors="coerce")
    df["roles_text"] = df["roles"].apply(lambda items: ", ".join(items))
    df["search_text"] = df.apply(
        lambda row: " ".join(
            [
                clean_text(row["name"]),
                clean_text(row["category"]),
                clean_text(row["audience"]),
                clean_text(row["host"]),
                clean_text(row["roles_text"]),
                clean_text(row["description"]),
            ]
        ),
        axis=1,
    )
    return df.sort_values(["source_type", "name"]).reset_index(drop=True)
