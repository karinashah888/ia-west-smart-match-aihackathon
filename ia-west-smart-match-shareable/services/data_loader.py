"""Robust CSV loaders and unified repository objects."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import pandas as pd
import streamlit as st

from utils.text import clean_text, normalize_column_name, split_semistructured
from services.opportunity_builder import build_unified_opportunities

DATA_FILES = {
    "courses": "data_cpp_course_schedule.csv",
    "events": "data_cpp_events_contacts.csv",
    "calendar": "data_event_calendar.csv",
    "speakers": "data_speaker_profiles.csv",
}


@dataclass
class DataBundle:
    courses: pd.DataFrame
    events: pd.DataFrame
    calendar: pd.DataFrame
    speakers: pd.DataFrame
    opportunities: pd.DataFrame


def _read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [normalize_column_name(col) for col in df.columns]
    for column in df.columns:
        df[column] = df[column].apply(clean_text)
    return df


def _prepare_courses(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["enrl_cap"] = pd.to_numeric(df["enrl_cap"], errors="coerce").fillna(0).astype(int)
    df["guest_lecture_fit_score"] = df["guest_lecture_fit"].map({"High": 1.0, "Medium": 0.65, "Low": 0.35}).fillna(0.5)
    df["days_list"] = df["days"].apply(split_semistructured)
    return df


def _prepare_events(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    alias_map = {
        "point_s_of_contact_published": "contact_name",
        "points_of_contact_published": "contact_name",
        "contact_email_phone_published": "contact_channel",
    }
    for source, target in alias_map.items():
        if source in df.columns and target not in df.columns:
            df[target] = df[source]
    df["volunteer_roles_list"] = df["volunteer_roles_fit"].apply(split_semistructured)
    df["audience_list"] = df["primary_audience"].apply(split_semistructured)
    return df


def _prepare_calendar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ia_event_date"] = pd.to_datetime(df["ia_event_date"], errors="coerce")
    df["nearby_universities_list"] = df["nearby_universities"].apply(split_semistructured)
    df["course_alignment_list"] = df["course_alignment"].apply(split_semistructured)
    return df


def _prepare_speakers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["expertise_tags_list"] = df["expertise_tags"].apply(split_semistructured)
    df["board_role_clean"] = df["board_role"].str.replace("—", "-", regex=False)
    return df


def resolve_base_path() -> Path:
    return Path(__file__).resolve().parents[1]


@st.cache_data(show_spinner=False)
def load_data(base_path: str | None = None) -> DataBundle:
    root = Path(base_path) if base_path else resolve_base_path()
    frames: Dict[str, pd.DataFrame] = {}
    for key, filename in DATA_FILES.items():
        path = root / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing required dataset: {path}")
        frames[key] = _read_csv(path)

    courses = _prepare_courses(frames["courses"])
    events = _prepare_events(frames["events"])
    calendar = _prepare_calendar(frames["calendar"])
    speakers = _prepare_speakers(frames["speakers"])
    opportunities = build_unified_opportunities(courses, events, calendar)
    return DataBundle(courses=courses, events=events, calendar=calendar, speakers=speakers, opportunities=opportunities)


def key_stats(bundle: DataBundle) -> dict:
    return {
        "volunteers": len(bundle.speakers),
        "campus_events": len(bundle.events),
        "courses": len(bundle.courses),
        "regions": bundle.calendar["region"].nunique(),
        "opportunities": len(bundle.opportunities),
        "avg_enrollment": int(bundle.courses["enrl_cap"].mean()),
    }
