# Hospital Quality Dashboard

## Project Goal

A Streamlit dashboard for exploring CMS hospital quality data, with three role-based views (Researcher, Healthcare Worker, Patient). Started as a small intro project to practice using Claude Code for an end-to-end data workflow; has since grown from a Minnesota-only proof of concept into a dashboard covering the full national CMS dataset.

## Dataset

CMS Hospital General Information — covers all US states and territories (~5,400 hospitals).

The dataset includes hospital names, locations, ownership types, emergency service status, and overall hospital ratings.

## Dashboard

Run locally:

```bash
pip install -r requirements.txt
python -m streamlit run src/dashboard.py
```

Run from the repo root — `dashboard.py` reads `data/processed/hospitals_clean.csv` as a relative path.

Three views, selected from the sidebar:

- **Researcher** — full filterable/sortable table (county, ownership, rating, emergency services), CSV export.
- **Healthcare Worker** — side-by-side comparison of 2-3 hospitals, selected by Facility ID (disambiguates hospitals that share a name).
- **Patient** — free-text search by name/city/ZIP, results as cards with plain-language labels.

A sidebar **State filter** (defaults to MN, with an "All States" option) scopes all three views. The Patient view caps rendered cards at 50 with a "refine your search" prompt when a search would otherwise return more.

## Pipeline

1. Download CMS hospital data.
2. Store the raw file in `data/raw`.
3. Clean and standardize selected columns across all states (`src/clean_data.py`).
4. Save the cleaned data to `data/processed`.
5. Generate summary analysis and visualizations (`src/analyze_data.py`, `src/visualize_data.py`) — optional, not required to run the dashboard.

## Files

- `src/clean_data.py` — cleans the raw CMS dataset.
- `src/dashboard.py` — the Streamlit dashboard.
- `src/analyze_data.py` — generates a written summary (`output/summary.md`).
- `src/visualize_data.py` — generates charts (`output/*.png`).
- `data/processed/hospitals_clean.csv` — cleaned national dataset.
- `tests/qa_dashboard_walkthrough.py` — QA script exercising all three views against synthetic edge-case data; run with `python tests/qa_dashboard_walkthrough.py`.

## Questions Explored

- How many hospitals are in the dataset, by state?
- What does the overall rating distribution look like?
- Which hospitals are top rated?
- What ownership types are most common?
- Which counties have the most hospitals?

## Limitations

This uses only one dataset. It does not yet include:
- Readmission rates
- Mortality rates
- Patient satisfaction scores
- Staffing data
- Insurance data
- Geographic mapping
- Multi-source entity matching

## Future Add-ons

Possible next steps:

1. Add CMS readmission data.
2. Add CMS patient satisfaction data.
3. Add a hospital map.
4. Add county-level demographic data.
5. Practice matching hospitals across multiple datasets.
