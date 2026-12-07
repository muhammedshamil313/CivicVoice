
import re
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from transformers import AutoTokenizer, AutoModel

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = ROOT / "data" / "translation_grievances.csv"
OUTPUT_FILE = ROOT / "results" / "three_model_comparison.csv"

MODEL_NAME = "ai4bharat/IndicBERTv2-MLM-only"

DEVICE = torch.device("cpu")
MAX_LENGTH = 128
BATCH_SIZE = 8


# =========================================
# 2. TEXT NORMALIZATION
# =========================================

def normalize_text(text):

    text = str(text).lower()
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =========================================
# 3. CREATE TF-IDF CLASSIFIER
# =========================================

def create_tfidf_model():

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


# =========================================
# 4. CREATE INDICBERT EMBEDDINGS
# =========================================

def create_indicbert_embeddings(texts):

    print("\nLoading IndicBERT...")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    model = AutoModel.from_pretrained(MODEL_NAME)

    model.to(DEVICE)
    model.eval()

    embeddings_list = []

    print("\nCreating IndicBERT embeddings...")

    for start in range(0, len(texts), BATCH_SIZE):

        batch = texts[start:start + BATCH_SIZE]

        inputs = tokenizer(
            batch,
            padding=True,
            truncation=True,
            max_length=MAX_LENGTH,
            return_tensors="pt"
        )

        inputs = {
            key: value.to(DEVICE)
            for key, value in inputs.items()
        }

        with torch.no_grad():

            outputs = model(**inputs)

            token_embeddings = outputs.last_hidden_state

            mask = inputs["attention_mask"].unsqueeze(-1)

            summed = (token_embeddings * mask).sum(dim=1)

            counts = mask.sum(dim=1).clamp(min=1)

            batch_embeddings = summed / counts

        embeddings_list.append(
            batch_embeddings.cpu().numpy()
        )

        print(
            f"Processed {min(start + BATCH_SIZE, len(texts))}"
            f"/{len(texts)} complaints"
        )

    del model

    return np.vstack(embeddings_list)


# =========================================
# 5. MAIN EXPERIMENT
# =========================================

def main():

    print("\n========== CIVICVOICE THREE-MODEL COMPARISON ==========")

    # Load dataset
    df = pd.read_csv(DATA_FILE)

    df = df.dropna(
        subset=[
            "complaint_text",
            "translated_text",
            "department",
            "language_type"
        ]
    ).reset_index(drop=True)

    print("\nTotal records:", len(df))

    # Prepare text
    X_original = df["complaint_text"].apply(
        normalize_text
    )

    X_translated = df["translated_text"].apply(
        normalize_text
    )

    y = df["department"].astype(str)

    # Same cross-validation folds for all models
    cv = StratifiedKFold(
        n_splits=3,
        shuffle=True,
        random_state=42
    )

    # =====================================
    # MODEL 1: ORIGINAL TF-IDF
    # =====================================

    print("\n[1/3] Evaluating Original TF-IDF...")

    original_predictions = cross_val_predict(
        create_tfidf_model(),
        X_original,
        y,
        cv=cv
    )

    # =====================================
    # MODEL 2: TRANSLATION + TF-IDF
    # =====================================

    print("\n[2/3] Evaluating Translation + TF-IDF...")

    translation_predictions = cross_val_predict(
        create_tfidf_model(),
        X_translated,
        y,
        cv=cv
    )

    # =====================================
    # MODEL 3: INDICBERT
    # =====================================

    print("\n[3/3] Evaluating IndicBERT...")

    indicbert_embeddings = create_indicbert_embeddings(
        X_original.tolist()
    )

    print("\nEmbedding shape:", indicbert_embeddings.shape)

    indicbert_classifier = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    )

    indicbert_predictions = cross_val_predict(
        indicbert_classifier,
        indicbert_embeddings,
        y,
        cv=cv
    )

    # =====================================
    # 6. FOLD-WISE ACCURACY
    # =====================================

    print("\n========== FOLD-WISE ACCURACY ==========")

    original_fold_scores = cross_val_score(
        create_tfidf_model(),
        X_original,
        y,
        cv=cv,
        scoring="accuracy"
    )

    translation_fold_scores = cross_val_score(
        create_tfidf_model(),
        X_translated,
        y,
        cv=cv,
        scoring="accuracy"
    )

    indicbert_fold_scores = cross_val_score(
        LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42
        ),
        indicbert_embeddings,
        y,
        cv=cv,
        scoring="accuracy"
    )

    fold_results = {
        "Original TF-IDF": original_fold_scores,
        "Translation + TF-IDF": translation_fold_scores,
        "IndicBERT": indicbert_fold_scores
    }

    for name, scores in fold_results.items():

        print(f"\n{name}")

        for i, score in enumerate(scores, start=1):

            print(f"Fold {i}: {score * 100:.2f}%")

        print(f"Mean: {scores.mean() * 100:.2f}%")

        print(
            f"Standard deviation: {scores.std() * 100:.2f}%"
        )

    # =====================================
    # 7. OVERALL ACCURACY COMPARISON
    # =====================================

    results = {
        "Original TF-IDF": accuracy_score(
            y, original_predictions
        ),

        "Translation + TF-IDF": accuracy_score(
            y, translation_predictions
        ),

        "IndicBERT + Logistic Regression": accuracy_score(
            y, indicbert_predictions
        )
    }

    print("\n========== FINAL ACCURACY COMPARISON ==========")

    for name, score in results.items():

        print(f"{name}: {score * 100:.2f}%")

    # =====================================
    # 8. CLASSIFICATION REPORTS
    # =====================================

    predictions_map = {
        "Original TF-IDF": original_predictions,
        "Translation + TF-IDF": translation_predictions,
        "IndicBERT": indicbert_predictions
    }

    for name, predictions in predictions_map.items():

        print(f"\n========== {name} REPORT ==========")

        print(
            classification_report(
                y,
                predictions,
                zero_division=0
            )
        )

        print("\nConfusion Matrix:")

        print(
            confusion_matrix(
                y,
                predictions,
                labels=sorted(y.unique())
            )
        )

    # =====================================
    # 9. LANGUAGE-WISE COMPARISON
    # =====================================

    df["original_prediction"] = original_predictions

    df["translation_prediction"] = translation_predictions

    df["indicbert_prediction"] = indicbert_predictions

    print("\n========== LANGUAGE-WISE ACCURACY ==========")

    for language, group in df.groupby("language_type"):

        print(f"\n{language}")

        print(
            "Original:",
            f"{accuracy_score(group['department'], group['original_prediction']) * 100:.2f}%"
        )

        print(
            "Translation:",
            f"{accuracy_score(group['department'], group['translation_prediction']) * 100:.2f}%"
        )

        print(
            "IndicBERT:",
            f"{accuracy_score(group['department'], group['indicbert_prediction']) * 100:.2f}%"
        )

    # =====================================
    # 10. SAVE RESULTS
    # =====================================

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nResults saved to:")

    print(OUTPUT_FILE)

    print("\n========== EXPERIMENT COMPLETED ==========")


# =========================================
# 11. RUN PROGRAM
# =========================================

if __name__ == "__main__":

    main()
