# IA West Smart Match CRM

IA West Smart Match is a polished Streamlit prototype for the IA West Smart Match Challenge. It turns the provided challenge datasets into a lightweight CRM that discovers university engagement opportunities, recommends volunteers with explainable scoring, drafts outreach, and tracks the engagement-to-membership pipeline.

## Why this fits the challenge
- Uses the provided CSVs as the source of truth for volunteer supply, campus opportunities, IA calendar context, and guest-lecture alignment.
- Demonstrates automated opportunity discovery beyond CPP through a rule-based text parser.
- Provides transparent volunteer-to-opportunity matching with configurable weights and clear explanations.
- Includes outreach generation, pipeline tracking, responsible AI guidance, and hackathon-ready documentation.
- Differentiates on usability and customizability through the Mood & Style Engine.

## Feature List
- Home page with metrics, workflow, and value framing.
- Opportunity Explorer with filters, search, unified event/course model, and discovery demo.
- Volunteer Matching with Quick Match Mode and Advanced Customize Mode.
- Outreach Generator for organizer, volunteer, student, and mentorship follow-ups.
- Pipeline Dashboard with funnel, utilization, regional distribution, and proxy scorecards.
- Responsible AI page with transparency, privacy, and bias guidance.
- Settings page with presets, sliders, tone controls, and session-based customization.

## Architecture Summary
- Streamlit multipage app
- Modular `services/` layer for data loading, matching, discovery, outreach, pipeline, and theming
- Shared `components/` for polished UI fragments
- Local-first execution with lightweight Python dependencies

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Repository Structure
```text
.
├── app.py
├── components/
├── docs/
├── pages/
├── services/
├── utils/
├── requirements.txt
└── README.md
```

## Demo Walkthrough
1. Start on the home page for the challenge framing and workflow.
2. Use Opportunity Explorer to select a course or campus event.
3. Open Volunteer Matching, choose a preset, and inspect the explainable score breakdown.
4. Generate outreach for the top volunteer match.
5. Finish on Pipeline Dashboard to show impact and membership conversion framing.

## Screenshots
- Home page placeholder
- Opportunity explorer placeholder
- Matching breakdown placeholder
- Outreach generator placeholder
- Pipeline dashboard placeholder

## Documentation
- [Growth strategy](docs/growth_strategy.md)
- [Measurement plan](docs/measurement_plan.md)
- [Responsible AI note](docs/responsible_ai_note.md)
- [Demo script](docs/demo_script.md)
- [Architecture](docs/architecture.md)

## Limitations
- Pipeline and conversion metrics are simulated proxies because the source data does not include historical outcomes.
- Calendar fit is heuristic because real volunteer availability is not part of the dataset.
- The discovery workflow is rule-based rather than web-scraped, to keep the demo local and reliable.

## Future Improvements
- Persist reviewed opportunities and outreach activity in a lightweight local database.
- Add feedback capture to tune presets based on real acceptance outcomes.
- Support CSV export, CRM handoff, and optional LLM-assisted outreach enhancement.
