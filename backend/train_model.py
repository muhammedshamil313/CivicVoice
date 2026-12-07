#TF-IDF and Logistic Regression training

from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline


# Locate project files
PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_DIR / "data" / "processed_grievances.csv"
MODEL_DIR = PROJECT_DIR / "models"
MODEL_FILE = MODEL_DIR / "department_classifier.joblib"


def main():
    # Load processed data
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    # Keep usable complaint texts and department labels
    df = df.dropna(subset=["normalized_text", "department"])

    X = df["normalized_text"].astype(str)
    y = df["department"].astype(str)

    # Check that each class has enough examples for 3-fold CV
    if y.value_counts().min() < 3:
        raise ValueError(
            "Each department needs at least 3 examples."
        )

    # Build the ML pipeline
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

    # Evaluate using 3-fold cross-validation
    cv = StratifiedKFold(
        n_splits=3,
        shuffle=True,
        random_state=42
    )

    scores = cross_val_score(
        model,
        X,
        y,
        cv=cv,
        scoring="accuracy"
    )

    print("Cross-validation accuracy:")
    for fold, score in enumerate(scores, start=1):
        print(f"Fold {fold}: {score:.2%}")

    print(f"Mean accuracy: {scores.mean():.2%}")

    # Train the final model using all available examples
    model.fit(X, y)

    # Save the trained model
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_FILE)

    print(f"\nModel saved successfully:\n{MODEL_FILE}")

    # Quick demonstration using new example sentences
    examples = [
        "Njangalude area-il water supply illa",
        "Hamare area mein electricity nahi hai",
        "Garbage collection has not happened",
        "School ke paas road mein bada pothole hai"
    ]

    print("\nSample predictions:")

    for complaint in examples:
        prediction = model.predict([complaint])[0]
        print(f"Complaint: {complaint}")
        print(f"Predicted department: {prediction}\n")


if __name__ == "__main__":
    main()