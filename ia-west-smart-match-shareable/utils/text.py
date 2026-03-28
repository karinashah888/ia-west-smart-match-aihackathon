"""Text cleaning and formatting helpers for the Smart Match prototype."""

from __future__ import annotations

import re
from typing import Iterable, List


def normalize_column_name(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower())
    return cleaned.strip("_")


def clean_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value).replace("\n", " ").strip()
    text = re.sub(r"\s+", " ", text)
    return text


def slugify(value: str) -> str:
    return normalize_column_name(value).replace("_", "-")


def split_semistructured(value: object) -> List[str]:
    text = clean_text(value)
    if not text:
        return []
    parts = re.split(r";|,|/|\|", text)
    return [part.strip() for part in parts if part.strip()]


def keyword_set(*parts: object) -> set[str]:
    tokens: set[str] = set()
    for part in parts:
        for token in re.findall(r"[a-zA-Z]{3,}", clean_text(part).lower()):
            tokens.add(token)
    return tokens


def title_case_words(items: Iterable[str]) -> str:
    return ", ".join(item.strip().title() for item in items if item.strip())


def short_list(items: Iterable[str], limit: int = 3) -> str:
    values = [item for item in items if item]
    if not values:
        return "None listed"
    if len(values) <= limit:
        return ", ".join(values)
    return ", ".join(values[:limit]) + f" +{len(values) - limit} more"
