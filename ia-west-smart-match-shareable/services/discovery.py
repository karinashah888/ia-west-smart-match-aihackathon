"""Discovery pipeline for simulating multi-university expansion."""

from __future__ import annotations

import re
from typing import Iterable, List

import pandas as pd

from utils.text import clean_text


DISCOVERY_KEYWORDS = {
    "AI / Hackathon": ["hackathon", "ai", "prototype", "demo day", "innovation challenge"],
    "Career services": ["career fair", "employer", "recruiting", "career", "networking night"],
    "Research symposium": ["research", "symposium", "poster", "faculty", "showcase"],
    "Entrepreneurship / Pitch": ["startup", "pitch", "founder", "venture", "accelerator"],
    "Guest lecture": ["lecture", "class", "course", "guest speaker", "marketing analytics"],
    "Marketing symposium": ["marketing symposium", "consumer insights", "brand summit", "market research"],
}

ROLE_PATTERNS = {
    "Judge": ["judge", "reviewer", "pitch evaluator"],
    "Mentor": ["mentor", "mentorship", "coach"],
    "Guest speaker": ["speaker", "guest lecturer", "keynote", "class visit"],
    "Panelist": ["panelist", "panel", "discussion"],
    "Workshop lead": ["workshop", "facilitator", "session lead"],
    "Volunteer": ["volunteer", "support"],
    "External discussant": ["discussant", "research reviewer", "faculty discussant"],
}

UNIVERSITY_FIXTURES = {
    "UCLA": {
        "region": "Los Angeles",
        "pages": [
            {
                "page_title": "UCLA Data Science Union AI Demo Night",
                "page_type": "simulated event page",
                "raw_text": """UCLA Data Science Union AI Demo Night
Student teams will present applied AI projects and need judges, mentor volunteers, and a guest speaker.
Audience: undergraduate and graduate students in data science, business, and product.
Date: 2026-05-05
Contact: dsunion@ucla.edu
URL: https://ucla.example.edu/ai-demo-night""",
            },
            {
                "page_title": "UCLA Marketing Analytics Symposium",
                "page_type": "simulated event page",
                "raw_text": """UCLA Marketing Analytics Symposium
Seeking panelists and workshop speakers for a student-facing symposium focused on consumer insights and experimentation.
Audience: marketing, economics, and business analytics students.
Contact: marketinglab@ucla.edu
URL: https://ucla.example.edu/marketing-symposium""",
            },
        ],
    },
    "USC": {
        "region": "Los Angeles",
        "pages": [
            {
                "page_title": "USC Product Hack Day",
                "page_type": "simulated event page",
                "raw_text": """USC Product Hack Day
Looking for judges, startup mentors, and keynote speakers for a weekend product and AI hackathon.
Audience: student builders, founders, designers, and engineers.
Date: 2026-06-14
Contact: productguild@usc.edu
URL: https://usc.example.edu/product-hack-day""",
            },
            {
                "page_title": "USC Marshall Career Connections Night",
                "page_type": "simulated event page",
                "raw_text": """USC Marshall Career Connections Night
Employer volunteers and panelists wanted for a networking and career fair style event.
Audience: undergraduate and MBA students.
Contact: marshallcareers@usc.edu""",
            },
        ],
    },
    "University of Washington": {
        "region": "Seattle",
        "pages": [
            {
                "page_title": "UW Foster Insights Career Fair",
                "page_type": "simulated event page",
                "raw_text": """UW Foster Insights Career Fair
Seeking employer volunteers, guest speakers, and mentors for a student career fair and industry mixer.
Audience: business, marketing, and information systems students.
Date: 2026-09-18
Contact: fostercareers@uw.edu
URL: https://uw.example.edu/insights-career-fair""",
            },
            {
                "page_title": "UW Research Methods Showcase",
                "page_type": "simulated event page",
                "raw_text": """UW Research Methods Showcase
Faculty and industry discussants invited for poster reviews and an applied research panel.
Audience: research students and early career analysts.
Contact: methodslab@uw.edu""",
            },
        ],
    },
    "Oregon State": {
        "region": "Portland",
        "pages": [
            {
                "page_title": "Oregon State Innovation Challenge",
                "page_type": "simulated event page",
                "raw_text": """Oregon State Innovation Challenge
Student founders need judges, mentors, and workshop leads for an entrepreneurship pitch competition.
Audience: startup-minded undergraduate and graduate students.
Date: 2026-04-20
Contact: innovate@oregonstate.edu""",
            },
            {
                "page_title": "Oregon State Marketing Research Guest Lecture Series",
                "page_type": "simulated event page",
                "raw_text": """Oregon State Marketing Research Guest Lecture Series
Guest speaker requested for a marketing research course with emphasis on survey design and consumer behavior.
Audience: marketing research students.
Contact: businessschool@oregonstate.edu""",
            },
        ],
    },
}

SEARCH_TEMPLATES = [
    "{university} hackathon",
    "{university} career fair",
    "{university} marketing symposium",
]


def _detect_category(text_lower: str) -> str:
    best_category = "General university engagement"
    best_score = 0
    for category, keywords in DISCOVERY_KEYWORDS.items():
        score = sum(keyword in text_lower for keyword in keywords)
        if score > best_score:
            best_category = category
            best_score = score
    if best_score > 0:
        return best_category
    return "General university engagement"


def _detect_roles(text_lower: str) -> list[str]:
    roles = []
    for role, patterns in ROLE_PATTERNS.items():
        if any(pattern in text_lower for pattern in patterns):
            roles.append(role)
    return roles or ["Guest speaker", "Mentor"]


def _detect_audience(text_lower: str) -> str:
    if "mba" in text_lower:
        return "MBA and undergraduate students"
    if "research" in text_lower:
        return "Researchers and students"
    if "founder" in text_lower or "startup" in text_lower:
        return "Student founders and innovators"
    if "career fair" in text_lower or "employer" in text_lower:
        return "Students seeking employer connections"
    if "student" in text_lower:
        return "Students"
    return "Mixed university audience"


def _detect_region(text_lower: str, hint: str | None = None) -> str:
    if hint:
        return hint
    if any(term in text_lower for term in ["ucla", "usc", "pomona"]):
        return "Los Angeles"
    if "washington" in text_lower or "uw" in text_lower:
        return "Seattle"
    if "oregon" in text_lower or "portland" in text_lower:
        return "Portland"
    return "Needs review"


def _extract_contact(text: str) -> tuple[str, str]:
    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    url_match = re.search(r"https?://\S+", text)
    return email_match.group(0) if email_match else "Not detected", url_match.group(0) if url_match else ""


def _extract_date(text: str) -> pd.Timestamp | pd.NaT:
    date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    return pd.to_datetime(date_match.group(1), errors="coerce") if date_match else pd.NaT


def _confidence(text_lower: str, roles: list[str], contact_channel: str, url: str) -> float:
    keyword_hits = sum(keyword in text_lower for keywords in DISCOVERY_KEYWORDS.values() for keyword in keywords)
    score = 0.4 + min(0.22, keyword_hits * 0.05) + min(0.18, len(roles) * 0.04)
    if contact_channel != "Not detected":
        score += 0.1
    if url:
        score += 0.08
    return min(0.97, score)


def standardized_opportunity(
    *,
    raw_text: str,
    source_label: str,
    source_type: str,
    university: str,
    region_hint: str | None = None,
    page_title: str | None = None,
) -> dict:
    text = clean_text(raw_text)
    text_lower = text.lower()
    roles = _detect_roles(text_lower)
    contact_channel, url = _extract_contact(text)
    date_hint = _extract_date(text)
    confidence = _confidence(text_lower, roles, contact_channel, url)
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    name = page_title or (lines[0][:90] if lines else "Imported opportunity")
    category = _detect_category(text_lower)
    audience = _detect_audience(text_lower)
    region = _detect_region(text_lower, region_hint)

    return {
        "name": name,
        "category": category,
        "roles": roles,
        "audience": audience,
        "region": region,
        "date_hint": date_hint,
        "contact_channel": contact_channel,
        "contact_name": university,
        "url": url,
        "description": text,
        "source_label": source_label,
        "source_type": source_type,
        "university": university,
        "data_origin": "Simulated expansion" if university != "CPP" else "Real CPP data",
        "source_confidence": confidence,
        "notes": [
            "Standardized by the modular discovery pipeline from raw text or HTML-like content.",
            "Designed to show how new campuses can be onboarded with minimal manual effort.",
        ],
    }


def parse_external_text(raw_text: str, university: str = "External university", source_type: str = "Raw text paste") -> dict:
    return standardized_opportunity(
        raw_text=raw_text,
        source_label="Manual paste parser",
        source_type=source_type,
        university=university,
    )


def preloaded_universities() -> list[str]:
    return list(UNIVERSITY_FIXTURES.keys())


def university_pages(university: str) -> list[dict]:
    return UNIVERSITY_FIXTURES.get(university, {}).get("pages", [])


def discovered_opportunities_for_university(university: str) -> list[dict]:
    fixture = UNIVERSITY_FIXTURES.get(university)
    if not fixture:
        return []
    return [
        standardized_opportunity(
            raw_text=page["raw_text"],
            source_label=page["page_title"],
            source_type=page["page_type"],
            university=university,
            region_hint=fixture["region"],
            page_title=page["page_title"],
        )
        for page in fixture["pages"]
    ]


def all_preloaded_opportunities() -> list[dict]:
    records: list[dict] = []
    for university in preloaded_universities():
        records.extend(discovered_opportunities_for_university(university))
    return records


def templated_search_queries(university: str) -> list[str]:
    return [template.format(university=university) for template in SEARCH_TEMPLATES]


def simulate_search_university(university: str) -> dict:
    queries = templated_search_queries(university)
    discovered = discovered_opportunities_for_university(university)
    if not discovered:
        raw_results = [
            standardized_opportunity(
                raw_text=f"""{university} hackathon and career programming
Looking for judges, speakers, and mentor volunteers for student-facing innovation events.
Contact: partnerships@{re.sub(r'[^a-z]+', '', university.lower())}.edu""",
                source_label=query,
                source_type="Simulated search result",
                university=university,
            )
            for query in queries
        ]
    else:
        raw_results = []
        for query, item in zip(queries, discovered):
            enriched = dict(item)
            enriched["source_label"] = query
            enriched["source_type"] = "Simulated search result"
            enriched["notes"] = item["notes"] + ["Search queries are templated to demonstrate scalable discovery playbooks."]
            raw_results.append(enriched)
    return {"queries": queries, "results": raw_results}


def discovery_examples() -> list[str]:
    return [
        "UCLA Data Science Club AI Demo Night\nLooking for judges and mentor volunteers for student prototype teams.\nDate: 2026-05-05\nContact: dsclub@ucla.edu",
        "Chapman University marketing analytics course seeks guest speaker for a late-April class session focused on consumer insights and survey design.",
    ]


def discovered_dataframe(records: Iterable[dict]) -> pd.DataFrame:
    rows = []
    for record in records:
        rows.append(
            {
                "Opportunity": record["name"],
                "University": record["university"],
                "Region": record["region"],
                "Category": record["category"],
                "Roles needed": ", ".join(record["roles"]),
                "Audience": record["audience"],
                "Source": record["source_type"],
                "Data label": record["data_origin"],
                "Source confidence": f'{int(record["source_confidence"] * 100)}%',
            }
        )
    return pd.DataFrame(rows)
