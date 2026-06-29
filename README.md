# Minnesota Hospital Quality Mini Project

## Project Goal

This is a small intro project to practice using Claude Code for an end-to-end data workflow.

The goal is to take a public healthcare dataset, clean it, analyze it, visualize it, and document the process.

This is intentionally small so it can be completed quickly and expanded later.

## Dataset

Dataset used:

CMS Hospital General Information

The dataset includes hospital names, locations, ownership types, emergency service status, and overall hospital ratings.

## Current Workflow

1. Download CMS hospital data.
2. Store the raw file in `data/raw`.
3. Filter the dataset to Minnesota hospitals.
4. Clean and standardize selected columns.
5. Save the cleaned data to `data/processed`.
6. Generate summary analysis.
7. Create visualizations.

## Files

- `src/clean_data.py` cleans the raw CMS dataset.
- `src/analyze_data.py` creates a written summary.
- `src/visualize_data.py` creates charts.
- `data/processed/mn_hospitals_clean.csv` is the cleaned Minnesota dataset.
- `output/summary.md` contains summary findings.
- `output/*.png` contains visualizations.

## Questions Explored

- How many Minnesota hospitals are in the dataset?
- What does the overall rating distribution look like?
- Which hospitals are top rated?
- What ownership types are most common?
- Which counties have the most hospitals?

## Limitations

This first version uses only one dataset.

It does not yet include:
- Readmission rates
- Mortality rates
- Patient satisfaction scores
- Staffing data
- Insurance data
- Geographic mapping
- Multi-source entity matching

## Why This Helps Prepare for the Larger Internship Project

This project practices the same basic workflow needed for larger research data projects:

public data intake → cleaning → standardization → analysis → visualization → documentation

The larger clergy abuse data project will involve more complex versions of these same steps, especially reconciling records across multiple sources and documenting limitations clearly.

## Future Add-ons

Possible next steps:

1. Add a Streamlit dashboard.
2. Add CMS readmission data.
3. Add CMS patient satisfaction data.
4. Add a hospital map.
5. Add county-level demographic data.
6. Practice matching hospitals across multiple datasets.