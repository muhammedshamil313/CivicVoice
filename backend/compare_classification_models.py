#Comparing both classifiers
import re
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


# -----------------------------------------
# PROJECT CONFIGURATION
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_ROOT / "data" / "translation_grievances.csv"

MODEL_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"

TRANSLATION_MODEL_FILE = (
    MODEL_DIR / "department_classifier_translation.joblib"
)


# -----------------------------------------
# CLASSIFIER CREATION
# -----------------------------------------

def create_model():

    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                min_df=1
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])


# -----------------------------------------
# MAIN FUNCTION
# -----------------------------------------
def normalize_text(text):

    text = str(text).lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()

def main():

    print("\n========== CIVICVOICE MODEL COMPARISON ==========")

    # Load dataset
    df = pd.read_csv(DATA_FILE)

    df = df.dropna(
        subset=[
            "normalized_text",
            "translated_text",
            "department",
            "language_type"
        ]
    ).reset_index(drop=True)

    print(f"\nTotal complaints: {len(df)}")

    # Original and translated text
    X_original = df["complaint_text"].apply(normalize_text)

    X_translated = df["translated_text"].apply(normalize_text)

    y = df["department"].astype(str)

    # Identical cross-validation folds
    cv = StratifiedKFold(
        n_splits=3,
        shuffle=True,
        random_state=42
    )

    # -----------------------------------------
    # ORIGINAL MODEL
    # -----------------------------------------

    print("\nTraining and evaluating original model...")

    original_model = create_model()

    original_predictions = cross_val_predict(
        original_model,
        X_original,
        y,
        cv=cv
    )

    original_accuracy = accuracy_score(
        y,
        original_predictions
    )

    # -----------------------------------------
    # TRANSLATION MODEL
    # -----------------------------------------

    print("\nTraining and evaluating translation model...")

    translation_model = create_model()

    translation_predictions = cross_val_predict(
        translation_model,
        X_translated,
        y,
        cv=cv
    )

    translation_accuracy = accuracy_score(
        y,
        translation_predictions
    )

    # -----------------------------------------
    # OVERALL COMPARISON
    # -----------------------------------------

    print("\n========== ACCURACY COMPARISON ==========")

    print(f"Original model:     {original_accuracy:.2%}")

    print(f"Translation model:  {translation_accuracy:.2%}")

    difference = (
        translation_accuracy - original_accuracy
    ) * 100

    print(f"Difference:         {difference:+.2f} percentage points")

    # -----------------------------------------
    # CLASSIFICATION REPORTS
    # -----------------------------------------

    print("\nORIGINAL MODEL REPORT")

    print(
        classification_report(
            y,
            original_predictions,
            zero_division=0
        )
    )

    print("\nTRANSLATION MODEL REPORT")

    print(
        classification_report(
            y,
            translation_predictions,
            zero_division=0
        )
    )

    # -----------------------------------------
    # LANGUAGE-WISE COMPARISON
    # -----------------------------------------

    df["original_prediction"] = original_predictions

    df["translation_prediction"] = translation_predictions

    print("\n========== LANGUAGE-WISE COMPARISON ==========")

    for language, group in df.groupby("language_type"):

        original_score = accuracy_score(
            group["department"],
            group["original_prediction"]
        )

        translation_score = accuracy_score(
            group["department"],
            group["translation_prediction"]
        )

        print(f"\n{language}")

        print(f"Original:     {original_score:.2%}")

        print(f"Translation:  {translation_score:.2%}")

    # -----------------------------------------
    # CONFUSION MATRICES
    # -----------------------------------------

    labels = sorted(y.unique())

    print("\nORIGINAL CONFUSION MATRIX")

    print(
        confusion_matrix(
            y,
            original_predictions,
            labels=labels
        )
    )

    print("\nTRANSLATION CONFUSION MATRIX")

    print(
        confusion_matrix(
            y,
            translation_predictions,
            labels=labels
        )
    )

    # -----------------------------------------
    # SAVE COMPARISON RESULTS
    # -----------------------------------------

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    comparison_file = RESULTS_DIR / "model_comparison.csv"

    df.to_csv(
        comparison_file,
        index=False,
        encoding="utf-8-sig"
    )

    # -----------------------------------------
    # TRAIN FINAL EXPERIMENTAL MODEL
    # -----------------------------------------

    translation_model.fit(
        X_translated,
        y
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(
        translation_model,
        TRANSLATION_MODEL_FILE
    )

    print("\nExperimental model saved to:")

    print(TRANSLATION_MODEL_FILE)

    print("\nComparison results saved to:")

    print(comparison_file)

    print("\n========== EXPERIMENT COMPLETED ==========")


if __name__ == "__main__":
    main()
