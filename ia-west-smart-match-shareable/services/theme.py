"""Theme, presets, and reusable UI styling."""

from __future__ import annotations

from copy import deepcopy

PALETTE = {
    "green_dark": "#214E34",
    "green": "#2D6A4F",
    "mustard": "#D4A017",
    "gold": "#E0B84F",
    "background": "#F7F5EF",
    "surface": "#FFFFFF",
    "text": "#1B1B1B",
    "muted": "#6B7280",
    "border": "#D9D6C8",
    "success": "#2E7D32",
    "warning": "#A16207",
}

BASE_WEIGHTS = {
    "topic_relevance": 0.3,
    "role_fit": 0.2,
    "geographic_proximity": 0.15,
    "calendar_fit": 0.15,
    "historical_conversion_proxy": 0.1,
    "student_interest_signal": 0.1,
}

PRESETS = {
    "Professional / Corporate": {
        "description": "Optimized for polished chapter outreach, dependable scheduling, and strong organizer confidence.",
        "weights": {
            "topic_relevance": 0.25,
            "role_fit": 0.22,
            "geographic_proximity": 0.15,
            "calendar_fit": 0.18,
            "historical_conversion_proxy": 0.12,
            "student_interest_signal": 0.08,
        },
        "preferred_roles": ["Panelist", "Judge", "Guest speaker"],
        "tone": "professional",
        "dashboard_voice": "executive",
    },
    "Educational / Mentorship": {
        "description": "Favors teaching alignment, student support, and guest lecture opportunities.",
        "weights": {
            "topic_relevance": 0.28,
            "role_fit": 0.22,
            "geographic_proximity": 0.12,
            "calendar_fit": 0.14,
            "historical_conversion_proxy": 0.08,
            "student_interest_signal": 0.16,
        },
        "preferred_roles": ["Guest speaker", "Mentor", "Workshop lead"],
        "tone": "supportive",
        "dashboard_voice": "student-first",
    },
    "Energetic / Hackathon": {
        "description": "Highlights innovation-heavy volunteers and events with fast-moving demo energy.",
        "weights": {
            "topic_relevance": 0.3,
            "role_fit": 0.2,
            "geographic_proximity": 0.1,
            "calendar_fit": 0.1,
            "historical_conversion_proxy": 0.12,
            "student_interest_signal": 0.18,
        },
        "preferred_roles": ["Judge", "Mentor", "Workshop speaker"],
        "tone": "energetic",
        "dashboard_voice": "momentum",
    },
    "Community / Networking": {
        "description": "Leans into relationship building, chapter visibility, and broad participation.",
        "weights": {
            "topic_relevance": 0.22,
            "role_fit": 0.18,
            "geographic_proximity": 0.18,
            "calendar_fit": 0.12,
            "historical_conversion_proxy": 0.12,
            "student_interest_signal": 0.18,
        },
        "preferred_roles": ["Panelist", "Guest speaker", "Volunteer"],
        "tone": "warm",
        "dashboard_voice": "community",
    },
    "Research / Academic": {
        "description": "Best for formal guest lectures, methods-focused courses, and research-facing opportunities.",
        "weights": {
            "topic_relevance": 0.32,
            "role_fit": 0.18,
            "geographic_proximity": 0.1,
            "calendar_fit": 0.16,
            "historical_conversion_proxy": 0.08,
            "student_interest_signal": 0.16,
        },
        "preferred_roles": ["Guest speaker", "External discussant", "Panelist"],
        "tone": "academic",
        "dashboard_voice": "analytical",
    },
    "Custom": {
        "description": "Start from balanced defaults and adjust every major lever.",
        "weights": BASE_WEIGHTS,
        "preferred_roles": [],
        "tone": "professional",
        "dashboard_voice": "balanced",
    },
}


def default_settings() -> dict:
    return {
        "preset": "Educational / Mentorship",
        "quick_mode": True,
        "weights": deepcopy(PRESETS["Educational / Mentorship"]["weights"]),
        "tone": PRESETS["Educational / Mentorship"]["tone"],
        "preferred_roles": PRESETS["Educational / Mentorship"]["preferred_roles"][:],
        "preferred_opportunity_types": ["Course", "Campus event"],
        "length": "Concise",
    }


def apply_preset(name: str) -> dict:
    preset = PRESETS.get(name, PRESETS["Custom"])
    settings = default_settings()
    settings["preset"] = name
    settings["weights"] = deepcopy(preset["weights"])
    settings["tone"] = preset["tone"]
    settings["preferred_roles"] = preset["preferred_roles"][:]
    return settings


def css() -> str:
    return f"""
    <style>
    :root {{
        --green-dark: {PALETTE["green_dark"]};
        --green: {PALETTE["green"]};
        --mustard: {PALETTE["mustard"]};
        --gold: {PALETTE["gold"]};
        --bg: {PALETTE["background"]};
        --surface: {PALETTE["surface"]};
        --text: {PALETTE["text"]};
        --muted: {PALETTE["muted"]};
        --border: {PALETTE["border"]};
    }}

    .stApp {{
        background:
            radial-gradient(circle at top right, rgba(224, 184, 79, 0.18), transparent 24%),
            radial-gradient(circle at top left, rgba(45, 106, 79, 0.10), transparent 28%),
            var(--bg);
    }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 3.5rem;
        max-width: 1120px;
    }}

    .hero {{
        background: linear-gradient(135deg, var(--green-dark), var(--green));
        color: white;
        padding: 1.8rem 2rem;
        border-radius: 24px;
        box-shadow: 0 14px 30px rgba(33, 78, 52, 0.14);
        margin-bottom: 1.1rem;
        border: 1px solid rgba(255,255,255,0.08);
    }}

    .hero h1, .hero h2, .hero h3, .hero p {{
        color: white !important;
    }}

    .section-card {{
        background: rgba(255,255,255,0.90);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        box-shadow: 0 6px 18px rgba(27, 27, 27, 0.05);
        margin-bottom: 0.9rem;
    }}

    .metric-card {{
        background: white;
        border-radius: 16px;
        border: 1px solid var(--border);
        padding: 0.95rem;
        box-shadow: 0 6px 18px rgba(27,27,27,0.05);
    }}

    .metric-label {{
        color: var(--muted);
        font-size: 0.9rem;
        margin-bottom: 0.25rem;
    }}

    .metric-value {{
        color: var(--green-dark);
        font-size: 1.8rem;
        font-weight: 700;
        line-height: 1.1;
    }}

    .pill {{
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        background: rgba(212, 160, 23, 0.14);
        color: var(--green-dark);
        border: 1px solid rgba(212, 160, 23, 0.3);
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 0.3rem;
        margin-bottom: 0.3rem;
    }}

    .subtle {{
        color: var(--muted);
        font-size: 0.95rem;
    }}

    .accent-header {{
        color: var(--green-dark);
        font-weight: 700;
        letter-spacing: -0.01em;
    }}

    .reason-list {{
        margin: 0;
        padding-left: 1.1rem;
    }}

    .reason-list li {{
        margin-bottom: 0.2rem;
    }}

    .small-note {{
        color: var(--muted);
        font-size: 0.82rem;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid var(--border);
        border-radius: 18px;
        overflow: hidden;
    }}

    .stTabs [data-baseweb="tab-list"] {{
        gap: 0.5rem;
    }}

    .stTabs [data-baseweb="tab"] {{
        background: rgba(255,255,255,0.72);
        border-radius: 999px;
        padding: 0.35rem 0.9rem;
        border: 1px solid var(--border);
    }}

    .stButton > button, .stDownloadButton > button {{
        border-radius: 999px;
        border: 1px solid rgba(33, 78, 52, 0.15);
        background: linear-gradient(180deg, #ffffff, #f6f2e6);
        color: var(--green-dark);
        font-weight: 600;
        padding: 0.45rem 1rem;
    }}
    </style>
    """
