import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_PATH = Path("data/processed/mn_hospitals_clean.csv")
OUTPUT_DIR = Path("output")

def save_rating_distribution(df):
    rated = df.dropna(subset=["Hospital overall rating"])
    counts = rated["Hospital overall rating"].value_counts().sort_index()

    plt.figure(figsize=(8, 5))
    counts.plot(kind="bar")
    plt.title("Minnesota Hospital Overall Rating Distribution")
    plt.xlabel("Overall Rating")
    plt.ylabel("Number of Hospitals")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "rating_distribution.png")
    plt.close()

def save_ownership_breakdown(df):
    counts = df["Hospital Ownership"].value_counts().head(10)

    plt.figure(figsize=(10, 6))
    counts.sort_values().plot(kind="barh")
    plt.title("Minnesota Hospitals by Ownership Type")
    plt.xlabel("Number of Hospitals")
    plt.ylabel("Ownership Type")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "ownership_breakdown.png")
    plt.close()

def save_top_rated_hospitals(df):
    rated = df.dropna(subset=["Hospital overall rating"]).copy()

    top = rated.sort_values(
        by=["Hospital overall rating", "Facility Name"],
        ascending=[False, True]
    ).head(15)

    labels = top["Facility Name"] + " (" + top["City/Town"] + ")"

    plt.figure(figsize=(10, 7))
    plt.barh(labels, top["Hospital overall rating"])
    plt.title("Top Rated Minnesota Hospitals")
    plt.xlabel("Overall Rating")
    plt.ylabel("Hospital")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "top_rated_hospitals.png")
    plt.close()

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH)

    save_rating_distribution(df)
    save_ownership_breakdown(df)
    save_top_rated_hospitals(df)

    print("Saved visualizations to output folder.")

if __name__ == "__main__":
    main()