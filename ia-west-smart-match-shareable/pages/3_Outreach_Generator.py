from __future__ import annotations

import streamlit as st

from components.ui import helper_box, hero, inject_css, info_card, section
from services.data_loader import load_data
from services.matching import rank_speakers
from services.outreach import generate_outreach_bundle
from services.theme import css, default_settings


st.set_page_config(page_title="Outreach Generator", layout="wide")
inject_css(css())
bundle = load_data()

if "settings" not in st.session_state:
    st.session_state.settings = default_settings()

hero(
    "What Should We Send Next?",
    "Choose an opportunity and a volunteer, then generate a message you can edit and send.",
    badge="Outreach",
)

opportunities = bundle.opportunities
helper_box("If you already ran a match, this page will use those results. If not, it will create a simple default match list for you.")

opportunity_name = st.selectbox("Select an opportunity", opportunities["name"].tolist(), key="outreach_opp")
selected_opp = opportunities[opportunities["name"] == opportunity_name].iloc[0]

latest_matches = st.session_state.get("latest_matches")
if latest_matches is None:
    latest_matches = rank_speakers(selected_opp, bundle.speakers, st.session_state.settings["weights"], st.session_state.settings.get("preferred_roles", [])).summary

volunteer_name = st.selectbox("Select a volunteer", latest_matches["name"].tolist(), key="outreach_volunteer")
selected_volunteer = latest_matches[latest_matches["name"] == volunteer_name].iloc[0].to_dict()
bundle_outreach = generate_outreach_bundle(selected_opp.to_dict(), selected_volunteer, st.session_state.settings)

if st.button("Generate Outreach"):
    st.session_state.outreach_generated = True

if not st.session_state.get("outreach_generated"):
    helper_box("Choose an opportunity and volunteer, then click Generate Outreach.")
else:
    section("Suggested drafts", "Pick the version you want, make quick edits, and copy the text.")
    for label, draft in bundle_outreach.items():
        with st.expander(label, expanded=label == "Organizer outreach email"):
            st.text_input("Subject line", value=draft["subject"], key=f"{label}_subject")
            st.text_area("Message", value=draft["body"], height=220, key=f"{label}_body")
            st.caption("Ready to copy and edit.")

with st.expander("Advanced details"):
    col1, col2 = st.columns(2)
    with col1:
        info_card("Current tone", st.session_state.settings.get("tone", "professional").title(), footer="Controlled in Settings.")
    with col2:
        info_card("Current length", st.session_state.settings.get("length", "Concise"), footer="Short or longer outreach drafts.")
