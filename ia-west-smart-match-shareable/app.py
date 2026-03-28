"""Home page for IA West Smart Match Challenge prototype."""

from __future__ import annotations

import streamlit as st

from components.ui import helper_box, hero, info_card, inject_css, metric_card, pills, section
from services.data_loader import key_stats, load_data
from services.theme import PRESETS, css, default_settings


st.set_page_config(page_title="IA West Smart Match", page_icon="🎓", layout="wide")
inject_css(css())

if "settings" not in st.session_state:
    st.session_state.settings = default_settings()

bundle = load_data()
stats = key_stats(bundle)

hero(
    "IA West Smart Match CRM",
    "A simple tool to help IA West find the right opportunity, pick the right volunteer, send the next message, and track what is working.",
    badge="Submission-ready prototype",
)

helper_box("Start with Opportunity Explorer, then move to Matching, Outreach, and Dashboard.")

col1, col2, col3 = st.columns(3)
with col1:
    metric_card("Volunteers", str(stats["volunteers"]), "People available to help")
with col2:
    metric_card("CPP opportunities", str(stats["campus_events"] + stats["courses"]), "Courses and campus events")
with col3:
    metric_card("Regions", str(stats["regions"]), "Event footprint")

section("How to use it", "Follow the workflow from left to right.")
cols = st.columns(3)
steps = [
    ("1. Explore opportunities", "See what is already available at CPP and what could be added from other schools."),
    ("2. Find the best fit", "Pick one opportunity and get a ranked list of volunteers with plain-language reasons."),
    ("3. Send the next message", "Generate ready-to-edit outreach and then check the dashboard for what is working."),
]
for col, (title, body) in zip(cols, steps):
    with col:
        info_card(title, body)

section("Why this matters", "This keeps the workflow lightweight for a volunteer-run chapter and makes recommendations easier to trust.")
left, right = st.columns([1, 1])
with left:
    info_card(
        "Simple, but flexible",
        "A style preset changes matching, outreach tone, and recommendations without forcing users into technical settings.",
        "Best for first-time users and quick demos.",
    )
with right:
    info_card("Built from the challenge files", "The app uses the provided CSVs for volunteers, CPP opportunities, IA event context, and course matching.", "No external API is required.")

section("Main pages")
feature_cols = st.columns(3)
cards = [
    ("Opportunity Explorer", "What opportunities should we consider?"),
    ("Volunteer Matching", "Who is the best fit for this opportunity?"),
    ("Pipeline Dashboard", "What is working, and where are we losing people?"),
]
for col, (title, body) in zip(feature_cols, cards):
    with col:
        info_card(title, body)

with st.expander("How this works"):
    pills(list(PRESETS.keys()))
    st.markdown("- Matching uses transparent scoring, not a black-box ranking.")
    st.markdown("- Outreach is template-based, so the app works offline.")
    st.markdown("- Dashboard metrics marked as proxies are simulated from the available data.")
