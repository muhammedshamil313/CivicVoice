#Text cleaning and dataset validation

from pathlib import Path
import re
import pandas as pd

# Find the project folders automatically
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "grievances.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "processed_grievances.csv"

# Columns required for CivicVoice
REQUIRED_COLUMNS = [
    "complaint_text",
    "department",
    "priority",
    "language_type",
]


def normalize_text(text):
    """Normalize text without removing meaningful code-mixed words."""
    if pd.isna(text):
        return ""

    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)

    return text


def main():
    # Check whether the original dataset exists
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    # Load the dataset
    df = pd.read_csv(DATA_FILE)

    # Check required columns
    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    print("Original dataset loaded successfully!")
    print(f"Total records: {len(df)}")

    # Check missing values and duplicates
    print("\nMissing values:")
    print(df[REQUIRED_COLUMNS].isna().sum())

    duplicate_count = df.duplicated(
        subset=["complaint_text"]
    ).sum()

    print(f"\nDuplicate complaint texts: {duplicate_count}")

    # Normalize complaint text
    df["normalized_text"] = df["complaint_text"].apply(
        normalize_text
    )

    # Remove records without usable text or labels
    df = df[
        (df["normalized_text"] != "")
        & df["department"].notna()
        & df["priority"].notna()
        & df["language_type"].notna()
    ].copy()

    # Save processed dataset
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nDepartment distribution:")
    print(df["department"].value_counts())

    print("\nLanguage distribution:")
    print(df["language_type"].value_counts())

    print("\nSample processed complaints:")
    print(df[["complaint_text", "normalized_text"]].head())

    print(f"\nProcessed dataset saved to:\n{OUTPUT_FILE}")


if __name__ == "__main__":
    main()