import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/processed/mn_hospitals_clean.csv")
OUTPUT_PATH = Path("output/summary.md")

def main():
    df = pd.read_csv(DATA_PATH)

    lines = []

    lines.append("# Minnesota Hospital Quality Summary\n")

    lines.append(f"Total Minnesota hospitals in dataset: **{len(df)}**\n")

    if "Hospital overall rating" in df.columns:
        rated = df.dropna(subset=["Hospital overall rating"])
        lines.append(f"Hospitals with ratings: **{len(rated)}**\n")

        if len(rated) > 0:
            avg_rating = rated["Hospital overall rating"].mean()
            lines.append(f"Average overall rating: **{avg_rating:.2f}**\n")

            lines.append("## Rating Distribution\n")
            rating_counts = rated["Hospital overall rating"].value_counts().sort_index()
            lines.append(rating_counts.to_markdown())
            lines.append("\n")

            lines.append("## Top Rated Hospitals\n")
            top = rated.sort_values(
                by=["Hospital overall rating", "Facility Name"],
                ascending=[False, True]
            ).head(15)

            display_cols = [
                "Facility Name",
                "City/Town",
                "County/Parish",
                "Hospital overall rating",
                "Hospital Ownership",
            ]
            display_cols = [col for col in display_cols if col in top.columns]
            lines.append(top[display_cols].to_markdown(index=False))
            lines.append("\n")

    if "Hospital Ownership" in df.columns:
        lines.append("## Ownership Breakdown\n")
        ownership_counts = df["Hospital Ownership"].value_counts()
        lines.append(ownership_counts.to_markdown())
        lines.append("\n")

    if "County/Parish" in df.columns:
        lines.append("## Counties With the Most Hospitals\n")
        county_counts = df["County/Parish"].value_counts().head(10)
        lines.append(county_counts.to_markdown())
        lines.append("\n")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")

    print(f"Saved summary to: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()