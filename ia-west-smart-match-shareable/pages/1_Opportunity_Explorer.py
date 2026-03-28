from __future__ import annotations

import pandas as pd
import streamlit as st

from components.ui import hero, inject_css, info_card, pills, section
from services.data_loader import load_data
import services.discovery as discovery
from services.theme import css


st.set_page_config(page_title="Opportunity Explorer", layout="wide")
inject_css(css())
bundle = load_data()
opportunities = bundle.opportunities.copy()

hero(
    "What Opportunities Should We Consider?",
    "Start with real CPP opportunities, then look at a few sample schools to see how expansion could work.",
    badge="Discover",
)

all_discovered = discovery.all_preloaded_opportunities()
cpp_regions = sorted(opportunities["region"].dropna().unique())
all_regions = sorted({*cpp_regions, *[record["region"] for record in all_discovered]})
all_categories = sorted({*opportunities["category"].unique(), *[record["category"] for record in all_discovered]})
all_roles = sorted({role for roles in opportunities["roles"] for role in roles} | {role for record in all_discovered for role in record["roles"]})

section("Simple workflow", "A user should be able to answer three questions quickly: what do we already have at CPP, what could we expand to next, and how do we add a new school?")
step1, step2, step3 = st.columns(3)
with step1:
    info_card("1. Start with CPP", "Browse the real course and event opportunities already loaded from the challenge CSVs.", footer="Real CPP data")
with step2:
    info_card("2. View other schools", "See simulated opportunities for UCLA, USC, University of Washington, and Oregon State.", footer="Simulated expansion")
with step3:
    info_card("3. Add a new school", "Paste event text or run a simple university search simulation to standardize new opportunities.", footer="Discovery pipeline")

tab1, tab2, tab3 = st.tabs(["CPP opportunities", "Other schools", "Add a new school"])

with tab1:
    section("CPP opportunities", "This view is only real CPP data so the user always knows what is already available today.")
    left, right = st.columns([1, 1.2])
    with left:
        source_filter = st.multiselect("Opportunity type", sorted(opportunities["source_type"].unique()), default=sorted(opportunities["source_type"].unique()))
        category_filter = st.multiselect("Category", sorted(opportunities["category"].unique()), default=sorted(opportunities["category"].unique()))
        role_filter = st.multiselect("Role needed", sorted({role for roles in opportunities["roles"] for role in roles}), default=[])
        search = st.text_input("Search CPP opportunities", placeholder="hackathon, mentorship, marketing research...")
    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**What this tab shows**")
        st.markdown("- Only real CPP opportunities from the provided challenge files")
        st.markdown("- Courses and campus events in one simple list")
        st.markdown("- Clear labels so there is no confusion with simulated expansion data")
        st.markdown("</div>", unsafe_allow_html=True)

    filtered = opportunities[
        opportunities["source_type"].isin(source_filter)
        & opportunities["category"].isin(category_filter)
    ].copy()
    if role_filter:
        filtered = filtered[filtered["roles"].apply(lambda items: any(role in items for role in role_filter))]
    if search:
        filtered = filtered[filtered["search_text"].str.contains(search, case=False, na=False)]

    display_cols = ["name", "source_type", "category", "region", "roles_text", "date_label", "fit_label"]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

    choice = st.selectbox("Pick a CPP opportunity", filtered["name"].tolist() if not filtered.empty else ["No matches"])
    if not filtered.empty:
        selected = filtered[filtered["name"] == choice].iloc[0]
        col1, col2 = st.columns([1.4, 1])
        with col1:
            info_card(selected["name"], selected["description"], footer=f'{selected["source_type"]} | Real CPP data')
            st.markdown(f"**Region**: {selected['region']}")
            st.markdown(f"**Contact**: {selected['contact_name']}")
            st.markdown(f"**Channel**: {selected['contact_channel']}")
        with col2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown("**Opportunity summary**")
            pills(selected["roles"])
            st.metric("Student interest proxy", f'{int(selected["student_interest_signal"] * 100)}%')
            st.metric("Conversion proxy", f'{int(selected["conversion_proxy"] * 100)}%')
            st.metric("Audience size proxy", int(selected["size_proxy"]))
            st.markdown('<div class="small-note">Label: Real CPP data</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    section("Other schools", "This is the expansion view. It clearly shows preloaded schools outside CPP and the regions they add.")
    school_cols = st.columns(4)
    schools = discovery.preloaded_universities()
    for col, school in zip(school_cols, schools):
        records = discovery.discovered_opportunities_for_university(school)
        region = records[0]["region"] if records else "Needs review"
        with col:
            info_card(school, f"{len(records)} preloaded discovered opportunities", footer=f"Region: {region}")

    overview1, overview2, overview3 = st.columns(3)
    with overview1:
        info_card("Preloaded schools", str(len(schools)), "Visible by default")
    with overview2:
        info_card("Expansion regions", str(len({record['region'] for record in all_discovered})), ", ".join(sorted({record['region'] for record in all_discovered})))
    with overview3:
        info_card("Discovered opportunities", str(len(all_discovered)), "All simulated expansion records")

    view_mode = st.radio("What do you want to see?", ["All schools together", "One school in detail"], horizontal=True)

    if view_mode == "All schools together":
        region_filter = st.multiselect("Regions", all_regions, default=all_regions)
        category_filter = st.multiselect("Categories", sorted({record["category"] for record in all_discovered}), default=sorted({record["category"] for record in all_discovered}))
        table = discovery.discovered_dataframe(
            [record for record in all_discovered if record["region"] in region_filter and record["category"] in category_filter]
        )
        st.dataframe(table, use_container_width=True, hide_index=True)
        st.caption("Everything in this table is labeled as simulated expansion so users can immediately distinguish it from CPP data.")
    else:
        university = st.selectbox("University Selector", schools)
        discovered = discovery.discovered_opportunities_for_university(university)
        st.dataframe(discovery.discovered_dataframe(discovered), use_container_width=True, hide_index=True)
        for page, record in zip(discovery.university_pages(university), discovered):
            with st.expander(page["page_title"], expanded=False):
                left, right = st.columns([1.1, 1])
                with left:
                    st.text_area("Simulated event page", value=page["raw_text"], height=180, key=f"page_{university}_{page['page_title']}")
                with right:
                    st.markdown('<div class="section-card">', unsafe_allow_html=True)
                    st.markdown(f"**Structured extracted opportunity**: {record['name']}")
                    st.markdown(f"**Region**: {record['region']}")
                    st.markdown(f"**Category**: {record['category']}")
                    st.markdown(f"**Roles needed**: {', '.join(record['roles'])}")
                    st.markdown(f"**Source Confidence**: {int(record['source_confidence'] * 100)}%")
                    st.markdown(f"**Data label**: {record['data_origin']}")
                    st.markdown("</div>", unsafe_allow_html=True)

    section("Search University", "Use a university name and the app generates simple discovery queries plus structured simulated results.")
    search_university = st.text_input("University name", value="University of Washington", placeholder="e.g., UCLA, USC, University of Washington")
    if st.button("Run university search simulation"):
        st.session_state.discovery_search = discovery.simulate_search_university(search_university)
        st.session_state.discovery_search_name = search_university

    search_result = st.session_state.get("discovery_search")
    search_name = st.session_state.get("discovery_search_name", search_university)
    if search_result:
        left, right = st.columns([1, 1.1])
        with left:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown("**Generated search queries**")
            for query in discovery.templated_search_queries(search_name):
                st.markdown(f"- `{query}`")
            st.markdown('<div class="small-note">Label: Simulated expansion</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        with right:
            st.dataframe(discovery.discovered_dataframe(search_result["results"]), use_container_width=True, hide_index=True)

with tab3:
    section("Add a new school", "Paste raw event text or HTML-like content and the pipeline turns it into one standardized opportunity object.")
    col1, col2 = st.columns([1.15, 1])
    with col1:
        example = st.selectbox("Starter example", ["Custom paste"] + discovery.discovery_examples())
        seed_text = "" if example == "Custom paste" else example
        raw_text = st.text_area("Raw event text", value=seed_text, height=220)
        manual_university = st.text_input("University name", value="External university")
        if st.button("Parse discovery input"):
            if raw_text.strip():
                st.session_state.discovery_result = discovery.parse_external_text(raw_text, university=manual_university)
            else:
                st.warning("Paste a short event description first.")
    with col2:
        result = st.session_state.get("discovery_result")
        if result:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown("**Standardized opportunity object**")
            st.markdown(f"**Event name**: {result['name']}")
            st.markdown(f"**University**: {result['university']}")
            st.markdown(f"**Region**: {result['region']}")
            st.markdown(f"**Category**: {result['category']}")
            st.markdown(f"**Roles needed**: {', '.join(result['roles'])}")
            st.markdown(f"**Audience**: {result['audience']}")
            st.markdown(f"**Contact info**: {result['contact_channel']}")
            st.markdown(f"**Source Confidence**: {int(result['source_confidence'] * 100)}%")
            st.markdown(f"**Data label**: {result['data_origin']}")
            for note in result["notes"]:
                st.markdown(f"- {note}")
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            info_card("What happens here", "Input raw text, extract event name, category, roles needed, audience, and contact info, then output one standardized opportunity record.", footer="This is the minimal scalable onboarding path.")
