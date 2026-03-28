from __future__ import annotations

import streamlit as st

from components.ui import hero, info_card, inject_css, section
from services.theme import css


st.set_page_config(page_title="Responsible AI", layout="wide")
inject_css(css())

hero(
    "Responsible AI",
    "A lightweight CRM can still be trustworthy. This page makes the matching logic, data limits, and human review expectations explicit.",
    badge="Trust",
)

section("Core safeguards")
col1, col2 = st.columns(2)
with col1:
    info_card("Privacy", "The prototype runs locally on CSV files and does not require external APIs for core functionality. Only operational volunteer and opportunity data should be stored, and student-level personal data should be added only with consent and clear retention rules.")
    info_card("Bias / Fairness", "Matching uses explainable heuristics and text similarity instead of opaque black-box ranking. Users can inspect every factor, reduce or rebalance weights, and override recommendations when context suggests a better choice.")
    info_card("Transparency", "Every score shows which fields contributed to the recommendation, where geographic or calendar heuristics were used, and which metrics are simulated proxies rather than observed outcomes.")
with col2:
    info_card("Consent and storage", "If the chapter expands beyond public contact information, it should document consent, retention, access controls, and deletion workflows for volunteers, organizers, and student participants.")
    info_card("Human-in-the-loop review", "Smart Match is decision support, not auto-assignment. A chapter leader should review the ranked list, confirm fit, edit outreach, and approve any real engagement.")
    info_card("Limits of inferred data", "Historical conversion, student interest, and some scheduling or regional compatibility signals are approximated from the available CSV data. They should guide prioritization, not be treated as ground truth.")

section("In-product transparency commitments")
st.markdown(
    """
    - Show factor-by-factor score breakdowns for every recommended volunteer.
    - Label all simulated metrics and heuristics directly in the interface.
    - Surface risk notes when proximity, calendar fit, or role alignment are weak.
    - Keep customization controls visible so humans can adapt the model to context.
    - Preserve a lightweight, local-first architecture for easier oversight and lower cost.
    """
)
