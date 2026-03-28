from __future__ import annotations

import plotly.express as px
import streamlit as st

from components.ui import helper_box, hero, info_card, inject_css, pills, section
from services.data_loader import load_data
from services.explainability import narrative_summary, score_breakdown_table
from services.matching import rank_speakers
from services.theme import PRESETS, apply_preset, css, default_settings


st.set_page_config(page_title="Volunteer Matching", layout="wide")
inject_css(css())
bundle = load_data()
opportunities = bundle.opportunities

if "settings" not in st.session_state:
    st.session_state.settings = default_settings()

hero(
    "Who Is The Best Fit For This Opportunity?",
    "Pick one event or course, then run a match to see the strongest volunteer options.",
    badge="Match",
)

settings = st.session_state.settings
helper_box("Start by selecting an event or course. Then choose a style preset and click Find Matches.")
opportunity_name = st.selectbox("Select an opportunity", opportunities["name"].tolist())
selected_opp = opportunities[opportunities["name"] == opportunity_name].iloc[0]
preset = st.selectbox("Choose a style", list(PRESETS.keys()), index=list(PRESETS.keys()).index(settings.get("preset", "Educational / Mentorship")))
if st.button("Find Matches"):
    st.session_state.settings = apply_preset(preset)
    settings = st.session_state.settings
    st.session_state.match_requested = True

with st.expander("Show Advanced Options"):
    settings["quick_mode"] = st.checkbox("Keep Quick Match Mode on by default", value=settings.get("quick_mode", True))
    settings["tone"] = st.select_slider("Outreach tone", options=["professional", "supportive", "energetic", "warm", "academic"], value=settings.get("tone", "supportive"))
    for key, label in [
        ("topic_relevance", "Topic match"),
        ("role_fit", "Role fit"),
        ("geographic_proximity", "Location fit"),
        ("calendar_fit", "Timing fit"),
        ("historical_conversion_proxy", "Likely follow-through"),
        ("student_interest_signal", "Student interest"),
    ]:
        settings["weights"][key] = st.slider(label, 0.0, 1.0, float(settings["weights"][key]), 0.01)
    settings["preferred_roles"] = st.multiselect(
        "Prioritize these roles",
        ["Judge", "Mentor", "Guest speaker", "Panelist", "Workshop lead", "Volunteer", "External discussant"],
        default=settings.get("preferred_roles", []),
    )
    st.session_state.settings = settings

section("Selected opportunity", "This is the opportunity the app will use for matching.")
left, right = st.columns([1.3, 1])
with left:
    info_card(selected_opp["name"], selected_opp["description"], footer=f'{selected_opp["source_type"]} | {selected_opp["region"]}')
with right:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("**Good to know**")
    pills(selected_opp["roles"])
    st.metric("Student interest", f'{int(selected_opp["student_interest_signal"] * 100)}%')
    st.metric("Likely follow-through", f'{int(selected_opp["conversion_proxy"] * 100)}%')
    st.markdown("</div>", unsafe_allow_html=True)

if not st.session_state.get("match_requested"):
    helper_box("Choose a style preset and click Find Matches.")
else:
    match_result = rank_speakers(selected_opp, bundle.speakers, settings["weights"], settings.get("preferred_roles", []))
    st.session_state.latest_matches = match_result.summary
    st.session_state.latest_opportunity = selected_opp.to_dict()

    section("Best matches", "These are the strongest volunteer options for this opportunity.")
    st.dataframe(
        match_result.summary[
            [
                "name",
                "board_role",
                "metro_region",
                "overall_score",
            ]
        ].head(5),
        use_container_width=True,
        hide_index=True,
    )

    top_choice = st.selectbox("View a match in detail", match_result.summary["name"].tolist())
    selected_match = match_result.summary[match_result.summary["name"] == top_choice].iloc[0]
    detail = match_result.detail[selected_match["speaker_id"]]

    col1, col2 = st.columns([1.1, 1])
    with col1:
        info_card(
            f'{selected_match["name"]} | {selected_match["overall_score"]:.1f}/100',
            narrative_summary(selected_opp, selected_match, detail),
            footer=f'{selected_match["title"]} at {selected_match["company"]}',
        )
        st.markdown("**Why this person stands out**")
        reason_defaults = {
            "Strong topic overlap between volunteer expertise and opportunity content.": "Strong fit because this speaker's expertise matches the event topic.",
            "Role alignment is high for the requested volunteer contribution.": "Best for this type of role.",
            "Volunteer is regionally close to the event footprint or university cluster.": "Good location fit for this campus.",
            "Opportunity has strong student engagement potential based on audience and scale proxies.": "Likely to connect well with students.",
        }
        for reason in detail["reasons"]:
            st.markdown(f"- {reason_defaults.get(reason, reason)}")
        st.markdown("**What to watch for**")
        if detail["risks"]:
            risk_defaults = {
                "Regional proximity is weak, so attendance may depend on virtual participation.": "Lower score because location is less aligned.",
                "Calendar fit is estimated from lightweight heuristics, not real volunteer availability.": "Lower score because timing is less aligned.",
                "Preset-preferred role emphasis reduced this match.": "This match may improve if you change the style preset.",
            }
            for risk in detail["risks"]:
                st.markdown(f"- {risk_defaults.get(risk, risk)}")
        else:
            st.markdown("- No major concerns were flagged.")
    with col2:
        if st.button("View Why This Match Was Chosen"):
            st.session_state.show_match_why = True
        if st.session_state.get("show_match_why"):
            breakdown = score_breakdown_table(selected_match)
            fig = px.bar(
                breakdown,
                x="Score",
                y="Factor",
                orientation="h",
                color="Score",
                color_continuous_scale=["#D4A017", "#2D6A4F"],
                range_x=[0, 100],
            )
            fig.update_layout(height=320, margin=dict(l=10, r=10, t=20, b=10), coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

    with st.expander("How this works"):
        st.markdown("- Topic match compares the speaker's background to the event or course topic.")
        st.markdown("- Role fit checks whether this person seems suited for judging, mentoring, speaking, or panel work.")
        st.markdown("- Location and timing are practical estimates, not live calendar data.")
        st.markdown("- Some scores are proxies because the challenge data does not include real historical outcomes.")
