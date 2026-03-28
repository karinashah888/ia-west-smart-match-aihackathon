from __future__ import annotations

import streamlit as st

from components.ui import helper_box, hero, info_card, inject_css, pills, section
from services.theme import PRESETS, apply_preset, css, default_settings


st.set_page_config(page_title="Settings and Customization", layout="wide")
inject_css(css())

if "settings" not in st.session_state:
    st.session_state.settings = default_settings()

settings = st.session_state.settings

hero(
    "How Should Smart Match Behave?",
    "Pick a style that feels right for your chapter, then open advanced options only if you need them.",
    badge="Customize",
)

helper_box("Most users only need one preset. Advanced controls are available below if you want more control.")

section("Choose a style", "This is the simplest way to change how matching and outreach behave.")
preset = st.selectbox("Style preset", list(PRESETS.keys()), index=list(PRESETS.keys()).index(settings.get("preset", "Educational / Mentorship")))
if st.button("Save Style"):
    st.session_state.settings = apply_preset(preset)
    settings = st.session_state.settings

info_card(preset, PRESETS[preset]["description"], footer=f'Tone: {PRESETS[preset]["tone"]}')

with st.expander("Show Advanced Options"):
    col1, col2 = st.columns([1.2, 1])
    with col1:
        settings["quick_mode"] = st.checkbox("Use quick mode by default", value=settings.get("quick_mode", True))
        settings["tone"] = st.select_slider("Message tone", options=["professional", "supportive", "energetic", "warm", "academic"], value=settings.get("tone", "supportive"))
        settings["length"] = st.radio("Message length", ["Concise", "Longer"], horizontal=True, index=0 if settings.get("length", "Concise") == "Concise" else 1)
        settings["preferred_opportunity_types"] = st.multiselect("Prefer these opportunity types", ["Course", "Campus event"], default=settings.get("preferred_opportunity_types", ["Course", "Campus event"]))
        settings["preferred_roles"] = st.multiselect(
            "Prefer these roles",
            ["Judge", "Mentor", "Guest speaker", "Panelist", "Workshop lead", "Volunteer", "External discussant"],
            default=settings.get("preferred_roles", []),
        )
    with col2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**Current emphasis**")
        pills(settings.get("preferred_roles", []))
        st.markdown("**Matching weights**")
        for key, label in [
            ("topic_relevance", "Topic match"),
            ("role_fit", "Role fit"),
            ("geographic_proximity", "Location fit"),
            ("calendar_fit", "Timing fit"),
            ("historical_conversion_proxy", "Likely follow-through"),
            ("student_interest_signal", "Student interest"),
        ]:
            settings["weights"][key] = st.slider(label, 0.0, 1.0, float(settings["weights"][key]), 0.01, key=f"settings_{key}")
        st.markdown("</div>", unsafe_allow_html=True)

st.session_state.settings = settings

with st.expander("How this works"):
    for name, preset_data in PRESETS.items():
        info_card(name, preset_data["description"], footer=f'Best for: {", ".join(preset_data["preferred_roles"]) if preset_data["preferred_roles"] else "Balanced custom workflow"}')
