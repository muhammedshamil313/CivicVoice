
from pathlib import Path

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score


PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_DIR / "data" / "processed_grievances.csv"
MODEL_DIR = PROJECT_DIR / "models"
MODEL_FILE = MODEL_DIR / "department_classifier_hybrid.joblib"


def main():

    # Load dataset
    df = pd.read_csv(DATA_FILE)

    df = df.dropna(
        subset=["normalized_text", "department"]
    )

    X = df["normalized_text"].astype(str)
    y = df["department"].astype(str)

    # Combine word and character TF-IDF
    features = FeatureUnion([
        (
            "word_tfidf",
            TfidfVectorizer(
                analyzer="word",
                ngram_range=(1, 2),
                min_df=1,
                sublinear_tf=True
            )
        ),
        (
            "char_tfidf",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                min_df=1,
                sublinear_tf=True
            )
        )
    ])

    # Build hybrid classifier
    model = Pipeline([
        ("features", features),
        (
            "classifier",
            LogisticRegression(
                max_iter=3000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    # Cross-validation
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

    print("\nHYBRID TF-IDF MODEL EVALUATION")

    for fold, score in enumerate(scores, start=1):
        print(f"Fold {fold}: {score:.2%}")

    print(f"Mean accuracy: {scores.mean():.2%}")

    # Train final hybrid model
    model.fit(X, y)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_FILE)

    print("\nHybrid model saved successfully:")
    print(MODEL_FILE)

    # Sample predictions
    examples = [
        "There is no water supply in our area",
        "Live electric wire hanging near school",
        "Garbage collection has not happened",
        "A large pothole is causing accidents"
    ]

    print("\nSAMPLE PREDICTIONS")

    for complaint in examples:
        prediction = model.predict([complaint])[0]

        print(f"\nComplaint: {complaint}")
        print(f"Predicted department: {prediction}")


if __name__ == "__main__":
    main()
