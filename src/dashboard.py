import pandas as pd
import streamlit as st
from pathlib import Path

DATA_PATH = Path("data/processed/mn_hospitals_clean.csv")

RATING_COL = "Hospital overall rating"

OWNERSHIP_LABELS = {
    "Voluntary non-profit - Private": "Nonprofit",
    "Voluntary non-profit - Other": "Nonprofit",
    "Voluntary non-profit - Church": "Nonprofit",
    "Government - Local": "Public",
    "Government - State": "Public",
    "Government - Federal": "Public",
    "Government - Hospital District or Authority": "Public",
    "Veterans Health Administration": "Public (VA)",
    "Proprietary": "For-profit",
}


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


def rating_label(rating):
    if pd.isna(rating):
        return "Not yet rated"
    return f"{int(rating)} / 5"


def rating_stars(rating):
    if pd.isna(rating):
        return "Not yet rated"
    filled = int(rating)
    return "★" * filled + "☆" * (5 - filled)


def friendly_ownership(ownership):
    return OWNERSHIP_LABELS.get(ownership, ownership)


def filter_by_rating(df, low, high, include_unrated):
    rated_mask = df[RATING_COL].between(low, high)
    if include_unrated:
        return df[rated_mask | df[RATING_COL].isna()]
    return df[rated_mask]


def render_researcher_view(df):
    st.header("Researcher View")
    st.caption("Full dataset, filterable and exportable.")

    counties = sorted(df["County/Parish"].dropna().unique())
    ownerships = sorted(df["Hospital Ownership"].dropna().unique())

    selected_counties = st.sidebar.multiselect("County/Parish", counties)
    selected_ownerships = st.sidebar.multiselect("Hospital Ownership", ownerships)
    emergency_filter = st.sidebar.radio("Emergency Services", ["All", "Yes", "No"])
    rating_range = st.sidebar.slider("Hospital overall rating", 1, 5, (1, 5))
    include_unrated = st.sidebar.checkbox("Include hospitals with no rating yet", value=True)

    filtered = df.copy()

    if selected_counties:
        filtered = filtered[filtered["County/Parish"].isin(selected_counties)]
    if selected_ownerships:
        filtered = filtered[filtered["Hospital Ownership"].isin(selected_ownerships)]
    if emergency_filter != "All":
        filtered = filtered[filtered["Emergency Services"] == emergency_filter]

    filtered = filter_by_rating(filtered, rating_range[0], rating_range[1], include_unrated)

    display = filtered.copy()
    display[RATING_COL] = display[RATING_COL].apply(rating_label)

    st.dataframe(display, use_container_width=True)
    st.caption(f"{len(filtered)} hospitals matched.")

    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered results as CSV",
        csv,
        "mn_hospitals_filtered.csv",
        "text/csv",
    )


def render_healthcare_worker_view(df):
    st.header("Healthcare Worker View")
    st.caption("Compare hospitals side by side.")

    include_unrated = st.sidebar.checkbox("Include hospitals with no rating yet", value=True)
    pool = df if include_unrated else df[df[RATING_COL].notna()]

    names = sorted(pool["Facility Name"].unique())
    selected = st.multiselect("Select 2-3 hospitals to compare", names, max_selections=3)

    if len(selected) < 2:
        st.info("Select at least 2 hospitals to compare.")
        return

    columns = st.columns(len(selected))
    for col, name in zip(columns, selected):
        row = pool[pool["Facility Name"] == name].iloc[0]
        with col:
            st.subheader(row["Facility Name"])
            st.write(f"**City/Town:** {row['City/Town']}")
            st.write(f"**County:** {row['County/Parish']}")
            st.write(f"**Hospital Type:** {row['Hospital Type']}")
            st.write(f"**Hospital Ownership:** {row['Hospital Ownership']}")
            st.write(f"**Emergency Services:** {row['Emergency Services']}")
            st.write(f"**Overall Rating:** {rating_label(row[RATING_COL])}")


def render_patient_view(df):
    st.header("Find a Hospital")

    query = st.text_input("Search by hospital name, city, or ZIP code")
    include_unrated = st.checkbox("Include hospitals with no rating yet", value=True)

    results = df if include_unrated else df[df[RATING_COL].notna()]

    if query:
        query_lower = query.lower()
        mask = (
            results["Facility Name"].str.lower().str.contains(query_lower)
            | results["City/Town"].str.lower().str.contains(query_lower)
            | results["ZIP Code"].astype(str).str.contains(query)
        )
        results = results[mask]

    st.caption(f"{len(results)} hospitals found.")

    for _, row in results.iterrows():
        with st.container(border=True):
            st.subheader(row["Facility Name"])
            st.write(rating_stars(row[RATING_COL]))

            if row["Emergency Services"] == "Yes":
                st.success("Has ER")
            else:
                st.warning("No ER")

            st.write(f"{row['Address']}, {row['City/Town']}, MN {row['ZIP Code']}")
            st.write(row["Telephone Number"])
            st.write(f"Ownership: {friendly_ownership(row['Hospital Ownership'])}")


def main():
    st.set_page_config(page_title="MN Hospital Quality", layout="wide")
    st.title("Minnesota Hospital Quality Dashboard")

    df = load_data()

    role = st.sidebar.selectbox(
        "I am a...",
        ["Researcher", "Healthcare Worker", "Patient"],
        index=2,
    )

    if role == "Researcher":
        render_researcher_view(df)
    elif role == "Healthcare Worker":
        render_healthcare_worker_view(df)
    else:
        render_patient_view(df)


if __name__ == "__main__":
    main()
