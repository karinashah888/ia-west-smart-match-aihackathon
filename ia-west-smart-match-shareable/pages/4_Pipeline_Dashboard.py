from __future__ import annotations

import plotly.express as px
import streamlit as st

from components.ui import helper_box, hero, inject_css, metric_card, section
from services.data_loader import load_data
from services.matching import rank_speakers
from services.pipeline import (
    conversion_proxy_view,
    opportunities_by_type,
    pipeline_funnel,
    regional_distribution,
    scorecard,
    strongest_opportunity_types,
    volunteer_utilization,
    volunteer_utilization_by_region,
)
from services.theme import css, default_settings


st.set_page_config(page_title="Pipeline Dashboard", layout="wide")
inject_css(css())
bundle = load_data()

if "settings" not in st.session_state:
    st.session_state.settings = default_settings()

hero(
    "What Is Working, And Where Are We Losing People?",
    "Use this page to spot where the pipeline is healthy, where it drops off, and where to focus next.",
    badge="Track",
)
helper_box("This dashboard starts with summaries first. Person-level details are tucked away below.")

selected_opp = bundle.opportunities.iloc[0]
matches = st.session_state.get("latest_matches")
if matches is None:
    matches = rank_speakers(selected_opp, bundle.speakers, st.session_state.settings["weights"], st.session_state.settings.get("preferred_roles", [])).summary

scorecard_data = scorecard(bundle.opportunities, matches)
col1, col2, col3 = st.columns(3)
with col1:
    metric_card("Total opportunities", f'{scorecard_data["total_opportunities"]}', "Events and courses")
with col2:
    metric_card("People moving forward", f'{pipeline_funnel(bundle.opportunities)["Count"].iloc[1]}', "Estimated IA event attendees")
with col3:
    metric_card("Biggest drop-off", scorecard_data["largest_drop_off"], "Where attention is needed")

funnel_df = pipeline_funnel(bundle.opportunities)
type_df = opportunities_by_type(bundle.opportunities)
region_df = regional_distribution(bundle.opportunities)
util_region_df = volunteer_utilization_by_region(matches)
conversion_df = conversion_proxy_view(bundle.opportunities)
strength_df = strongest_opportunity_types(bundle.opportunities)

left, right = st.columns([1, 1])
with left:
    section("1. How many people are moving through the pipeline?", "This shows the estimated flow from first campus contact to later-stage membership.")
    fig = px.funnel(funnel_df, x="Count", y="Stage", color="Stage", color_discrete_sequence=["#2D6A4F", "#3C7A57", "#508E68", "#6FA07C", "#A1B889", "#D4A017"])
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
with right:
    section("2. Which regions deserve more attention?", "Higher or lower utilization by region can help guide where to focus recruiting and outreach.")
    fig = px.bar(util_region_df.sort_values("Projected utilization"), x="Projected utilization", y="region", orientation="h", color="Projected utilization", color_continuous_scale=["#D4A017", "#2D6A4F"])
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns([1, 1])
with left:
    section("3. Which types of opportunities perform best?", "This combines likely follow-through and student interest into a simple strength view.")
    fig = px.bar(strength_df.head(8), x="strength_score", y="category", orientation="h", color="strength_score", color_continuous_scale=["#D4A017", "#214E34"])
    fig.update_layout(height=350, xaxis_title="Strength score", yaxis_title="", margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)
with right:
    section("4. Which categories or regions need attention?", "Use this to see where the opportunity mix is strongest or thinnest.")
    fig = px.bar(region_df, x="region", y="count", color="count", color_continuous_scale=["#E0B84F", "#214E34"])
    fig.update_layout(height=350, xaxis_title="", yaxis_title="Count", margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

with st.expander("View more detail"):
    section("Opportunity mix")
    fig = px.bar(type_df, x="category", y="count", color="source_type", barmode="group", color_discrete_sequence=["#214E34", "#D4A017"])
    fig.update_layout(height=350, xaxis_title="", yaxis_title="Count", margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)
    section("Top performers table")
    st.dataframe(conversion_df, use_container_width=True, hide_index=True)
    section("Volunteer drill-down")
    st.dataframe(volunteer_utilization(matches), use_container_width=True, hide_index=True)

with st.expander("How this works"):
    st.markdown("- Counts on this page are estimates based on the available challenge data.")
    st.markdown("- Anything labeled as a proxy is simulated because historical conversion data is not included.")
    st.markdown("- Individual volunteer names are kept in drill-down sections so the main dashboard stays focused on decisions.")
