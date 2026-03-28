# Architecture

## Repository Structure
- `app.py`: home page and workflow overview.
- `pages/`: Streamlit multipage interface for exploration, matching, outreach, dashboarding, responsible AI, and settings.
- `components/ui.py`: shared cards, hero sections, pills, and CSS injection helpers.
- `services/data_loader.py`: robust CSV loading, cleaning, caching, and repository bundle assembly.
- `services/opportunity_builder.py`: unifies events and courses into a shared opportunity model.
- `services/matching.py`: explainable matching engine and factor scoring.
- `services/outreach.py`: mood-aware template generation for communications.
- `services/discovery.py`: rule-based discovery parser for external opportunity text.
- `services/pipeline.py`: funnel, utilization, and impact proxy analytics.
- `services/theme.py`: design tokens, presets, and customization defaults.
- `utils/text.py`: normalization and parsing helpers.

## Data Flow
1. Load and normalize the four provided CSVs.
2. Standardize courses and events into one opportunity table.
3. Use IA calendar context to enrich opportunities with regional and timing hints.
4. Rank volunteers against a selected opportunity using configurable weights.
5. Feed the selected opportunity and volunteer into outreach templates and analytics views.

## Matching Logic Summary
- Topic relevance: TF-IDF + cosine similarity between opportunity text and volunteer profile text.
- Role fit: keyword-based alignment to roles such as judge, mentor, speaker, panelist, workshop lead, and discussant.
- Geographic proximity: transparent heuristics comparing volunteer metro region to opportunity region.
- Calendar fit: timing and format proxy using IA event windows and delivery mode.
- Historical conversion proxy: simulated estimate derived from opportunity characteristics and volunteer profile indicators.
- Student interest signal: simulated estimate using audience, enrollment size, recurrence, and fit signals.

## Customization Engine Summary
- Quick Match Mode applies one preset with clear defaults.
- Advanced Customize Mode exposes weight sliders, tone controls, preferred roles, and preferred opportunity types.
- Presets change more than scores: they also affect outreach voice and overall framing.
- All settings persist in Streamlit session state for a cohesive live demo.
