import pandas as pd
from pathlib import Path

RAW_PATH = Path("data/raw/hospital_general_information.csv")
PROCESSED_PATH = Path("data/processed/mn_hospitals_clean.csv")

def main():
    df = pd.read_csv(RAW_PATH, dtype=str)

    print(f"Raw rows: {len(df)}")
    print("Columns found:")
    print(df.columns.tolist())

    # Filter to Minnesota hospitals
    mn = df[df["State"] == "MN"].copy()

    # Columns we want to keep
    columns_to_keep = [
        "Facility ID",
        "Facility Name",
        "Address",
        "City/Town",
        "State",
        "ZIP Code",
        "County/Parish",
        "Telephone Number",
        "Hospital Type",
        "Hospital Ownership",
        "Emergency Services",
        "Hospital overall rating",
    ]

    # Keep only columns that actually exist in the file
    existing_columns = [col for col in columns_to_keep if col in mn.columns]
    mn = mn[existing_columns].copy()

    # Convert rating to numeric
    if "Hospital overall rating" in mn.columns:
        mn["Hospital overall rating"] = pd.to_numeric(
            mn["Hospital overall rating"],
            errors="coerce"
        )

    # Drop exact duplicate rows
    mn = mn.drop_duplicates()

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    mn.to_csv(PROCESSED_PATH, index=False)

    print(f"Minnesota rows: {len(mn)}")
    print(f"Saved cleaned data to: {PROCESSED_PATH}")

if __name__ == "__main__":
    main()
