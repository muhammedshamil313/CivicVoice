#Preparing 240 translated/retained records
from pathlib import Path

import pandas as pd

from translation import translate_to_english


# -----------------------------------------
# PROJECT CONFIGURATION
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "processed_grievances.csv"

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "translation_grievances.csv"
)

SUPPORTED_LANGUAGES = [
    "english",
    "malayalam",
    "kannada",
    "tamil"
]


# -----------------------------------------
# MAIN FUNCTION
# -----------------------------------------

def main():

    print("Loading original grievance dataset...")

    df = pd.read_csv(INPUT_FILE)

    # Keep only supported native-script language groups
    df = df[
        df["language_type"].str.lower().isin(
            SUPPORTED_LANGUAGES
        )
    ].copy()

    print(f"Selected complaints: {len(df)}")

    translated_texts = []

    print("\nStarting translation...\n")

    for index, row in df.iterrows():

        complaint = str(row["complaint_text"])

        language = str(row["language_type"]).lower()

        try:

            translated = translate_to_english(
                complaint,
                language
            )

            translated_texts.append(translated)

            print(
                f"{index + 1}: {language} -> "
                f"{translated}"
            )

        except Exception as error:

            print(
                f"Translation failed for row {index}: {error}"
            )

            raise

    df["translated_text"] = translated_texts

    # Save translated dataset
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nTranslation completed successfully!")

    print(f"Total translated/retained records: {len(df)}")

    print(f"\nDataset saved to:\n{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
