#Classification report and confusion matrix
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "processed_grievances.csv"
RESULTS_DIR = PROJECT_DIR / "results"


def main():

    # Step 1: Load dataset
    df = pd.read_csv(DATA_FILE)

    df = df.dropna(
        subset=["normalized_text", "department", "language_type"]
    ).reset_index(drop=True)

    X = df["normalized_text"].astype(str)
    y = df["department"].astype(str)

    # Step 2: Build classifier
    model = Pipeline([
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

    # Step 3: Cross-validation
    cv = StratifiedKFold(
        n_splits=3,
        shuffle=True,
        random_state=42
    )

    predictions = cross_val_predict(
        model,
        X,
        y,
        cv=cv
    )

    df["predicted_department"] = predictions

    # Step 4: Overall accuracy
    overall_accuracy = accuracy_score(y, predictions)

    print("\n========== CIVICVOICE MODEL EVALUATION ==========")

    print("\nOVERALL CROSS-VALIDATED ACCURACY")
    print(f"{overall_accuracy:.2%}")

    # Step 5: Classification report
    print("\nDEPARTMENT-WISE CLASSIFICATION REPORT")

    print(
        classification_report(
            y,
            predictions,
            zero_division=0
        )
    )

    # Step 6: Language-wise accuracy
    print("\nACCURACY BY LANGUAGE")

    for language, group in df.groupby("language_type"):

        accuracy = accuracy_score(
            group["department"],
            group["predicted_department"]
        )

        print(
            f"{language}: {accuracy:.2%} "
            f"({len(group)} complaints)"
        )

    # Step 7: Confusion matrix
    labels = sorted(y.unique())

    matrix = confusion_matrix(
        y,
        predictions,
        labels=labels
    )

    print("\nCONFUSION MATRIX")
    print("Department order:", labels)
    print(matrix)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=labels
    )

    display.plot(
        cmap="Blues",
        xticks_rotation=45
    )

    plt.title("CivicVoice Department Classification")
    plt.tight_layout()

    matrix_file = RESULTS_DIR / "confusion_matrix.png"

    plt.savefig(matrix_file, dpi=300)
    plt.close()

    print(f"\nConfusion matrix saved to:\n{matrix_file}")

    # Step 8: Misclassified complaints
    mistakes = df[
        df["department"] != df["predicted_department"]
    ]

    print("\nMISCLASSIFIED COMPLAINTS")
    print(f"Total mistakes: {len(mistakes)}")

    for _, row in mistakes.iterrows():

        print("\nComplaint:", row["complaint_text"])
        print("Actual department:", row["department"])
        print("Predicted department:", row["predicted_department"])
        print("Language:", row["language_type"])

    # Step 9: Save detailed evaluation
    evaluation_file = RESULTS_DIR / "evaluation_results.csv"

    df.to_csv(evaluation_file, index=False)

    print(f"\nDetailed results saved to:\n{evaluation_file}")

    print("\n========== EVALUATION COMPLETED ==========")


if __name__ == "__main__":
    main()
