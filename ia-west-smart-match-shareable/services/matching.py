"""Explainable volunteer-to-opportunity scoring logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.text import clean_text, keyword_set, split_semistructured

ROLE_KEYWORDS = {
    "Judge": {"judge", "review", "panel", "pitch"},
    "Mentor": {"mentor", "mentorship", "coach", "support"},
    "Guest speaker": {"speaker", "guest", "lecture", "teaching", "class"},
    "Panelist": {"panel", "discussion", "speaker"},
    "Workshop lead": {"workshop", "facilitator", "speaker"},
    "Volunteer": {"volunteer", "community", "support"},
    "External discussant": {"research", "discussant", "academic", "methods"},
}

REGION_SYNONYMS = {
    "Los Angeles": {"los angeles", "west", "long beach", "orange county"},
    "San Diego": {"san diego"},
    "San Francisco": {"san francisco", "bay area"},
    "Seattle": {"seattle"},
    "Portland": {"portland"},
    "Ventura / Thousand Oaks": {"ventura", "thousand oaks"},
}


@dataclass
class MatchResult:
    summary: pd.DataFrame
    detail: Dict[str, dict]


def _normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    total = sum(max(0.0, value) for value in weights.values())
    if total <= 0:
        return {key: 1 / len(weights) for key in weights}
    return {key: max(0.0, value) / total for key, value in weights.items()}


def _topic_scores(opportunity: pd.Series, speakers_df: pd.DataFrame) -> np.ndarray:
    corpus = [clean_text(opportunity["search_text"])]
    for _, speaker in speakers_df.iterrows():
        corpus.append(
            " ".join(
                [
                    speaker["name"],
                    speaker["board_role"],
                    speaker["title"],
                    speaker["company"],
                    speaker["expertise_tags"],
                ]
            )
        )
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(corpus)
    return cosine_similarity(matrix[0:1], matrix[1:]).flatten()


def _role_fit(opportunity: pd.Series, speaker: pd.Series, preferred_roles: List[str]) -> float:
    opportunity_roles = split_semistructured(opportunity["roles_text"])
    target_roles = opportunity_roles + preferred_roles
    speaker_keywords = keyword_set(speaker["title"], speaker["board_role"], speaker["expertise_tags"])
    score = 0.1
    for role in target_roles:
        for canonical_role, role_terms in ROLE_KEYWORDS.items():
            if canonical_role.lower() in role.lower() or role.lower() in canonical_role.lower():
                overlap = len(speaker_keywords & role_terms)
                score = max(score, 0.5 + min(0.5, overlap * 0.2))
    if "president" in speaker["board_role"].lower() or "director" in speaker["board_role"].lower():
        score += 0.08
    return float(min(1.0, score))


def _geo_fit(opportunity: pd.Series, speaker: pd.Series) -> float:
    opportunity_region = clean_text(opportunity["region"]).lower()
    speaker_region = clean_text(speaker["metro_region"]).lower()
    if not opportunity_region or not speaker_region:
        return 0.45
    if opportunity_region in speaker_region or speaker_region in opportunity_region:
        return 1.0
    for canonical, aliases in REGION_SYNONYMS.items():
        if opportunity_region in canonical.lower() or canonical.lower() in opportunity_region:
            if any(alias in speaker_region for alias in aliases):
                return 0.82
        if any(alias in opportunity_region for alias in aliases) and canonical.lower() in speaker_region:
            return 0.82
    if "los angeles" in opportunity_region and any(term in speaker_region for term in ["ventura", "orange", "long beach", "west"]):
        return 0.7
    return 0.35


def _calendar_fit(opportunity: pd.Series, speaker: pd.Series) -> float:
    board_role = clean_text(speaker["board_role"]).lower()
    mode = clean_text(opportunity["mode"]).lower()
    score = 0.55
    if "president" in board_role or "treasurer" in board_role:
        score -= 0.05
    if "director" in board_role:
        score += 0.07
    if "hybrid" in mode or "sync" in mode:
        score += 0.08
    if opportunity["date_hint"] is not pd.NaT and pd.notna(opportunity["date_hint"]):
        month = int(opportunity["date_hint"].month)
        if month in {4, 5, 9, 10}:
            score += 0.08
    return float(min(1.0, max(0.2, score)))


def _historical_conversion_proxy(opportunity: pd.Series, speaker: pd.Series) -> float:
    proxy = float(opportunity["conversion_proxy"])
    title_text = clean_text(speaker["title"]).lower()
    if any(term in title_text for term in ["innovation", "growth", "strategy", "marketing"]):
        proxy += 0.08
    if "mentorship" in speaker["expertise_tags"].lower():
        proxy += 0.06
    return float(min(1.0, proxy))


def _student_interest_signal(opportunity: pd.Series, speaker: pd.Series) -> float:
    base = float(opportunity["student_interest_signal"])
    tags = clean_text(speaker["expertise_tags"]).lower()
    if any(term in tags for term in ["ai", "innovation", "analytics", "brand", "qualitative", "research"]):
        base += 0.08
    return float(min(1.0, base))


def _reasons(row: pd.Series, preferred_roles: List[str]) -> tuple[list[str], list[str]]:
    reasons = []
    risks = []
    if row["topic_relevance"] >= 0.55:
        reasons.append("Strong topic overlap between volunteer expertise and opportunity content.")
    if row["role_fit"] >= 0.7:
        reasons.append("Role alignment is high for the requested volunteer contribution.")
    if row["geographic_proximity"] >= 0.8:
        reasons.append("Volunteer is regionally close to the event footprint or university cluster.")
    if row["student_interest_signal"] >= 0.75:
        reasons.append("Opportunity has strong student engagement potential based on audience and scale proxies.")
    if preferred_roles and row["role_fit"] < 0.55:
        risks.append("Preset-preferred role emphasis reduced this match.")
    if row["geographic_proximity"] < 0.45:
        risks.append("Regional proximity is weak, so attendance may depend on virtual participation.")
    if row["calendar_fit"] < 0.5:
        risks.append("Calendar fit is estimated from lightweight heuristics, not real volunteer availability.")
    return reasons[:3], risks[:3]


def rank_speakers(
    opportunity: pd.Series,
    speakers_df: pd.DataFrame,
    weights: Dict[str, float],
    preferred_roles: List[str] | None = None,
) -> MatchResult:
    preferred_roles = preferred_roles or []
    normalized_weights = _normalize_weights(weights)
    topic_scores = _topic_scores(opportunity, speakers_df)
    records = []
    detail = {}
    for index, (_, speaker) in enumerate(speakers_df.iterrows()):
        metrics = {
            "topic_relevance": float(topic_scores[index]),
            "role_fit": _role_fit(opportunity, speaker, preferred_roles),
            "geographic_proximity": _geo_fit(opportunity, speaker),
            "calendar_fit": _calendar_fit(opportunity, speaker),
            "historical_conversion_proxy": _historical_conversion_proxy(opportunity, speaker),
            "student_interest_signal": _student_interest_signal(opportunity, speaker),
        }
        overall = sum(metrics[key] * normalized_weights[key] for key in normalized_weights)
        risks = []
        if "ai" in opportunity["search_text"].lower() and "ai" not in speaker["expertise_tags"].lower():
            risks.append("AI relevance is inferred from adjacent expertise rather than explicit AI work.")
        reasons, extra_risks = _reasons(pd.Series(metrics), preferred_roles)
        risks.extend(extra_risks)
        record = {
            "speaker_id": f"speaker-{index+1}",
            "name": speaker["name"],
            "board_role": speaker["board_role"],
            "metro_region": speaker["metro_region"],
            "company": speaker["company"],
            "title": speaker["title"],
            "expertise_tags": speaker["expertise_tags"],
            "overall_score": round(overall * 100, 1),
            **{key: round(value * 100, 1) for key, value in metrics.items()},
        }
        detail[record["speaker_id"]] = {
            "reasons": reasons,
            "risks": risks[:3],
            "metrics": metrics,
            "speaker": speaker.to_dict(),
        }
        records.append(record)

    summary = pd.DataFrame(records).sort_values("overall_score", ascending=False).reset_index(drop=True)
    return MatchResult(summary=summary, detail=detail)
