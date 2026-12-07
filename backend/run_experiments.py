from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.pipeline import Pipeline

# ---------------- settings ----------------
TARGET = "department"      # change to "priority" to run the same experiment on priority
SEED = 42
N_SPLITS = 5
N_REPEATS = 5
# ------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "processed_grievances.csv"
RESULT_FILE = PROJECT_DIR / "data" / f"experiment_results_{TARGET}.csv"


def make_model(kind):
    if kind == "word":
        vectorizer = TfidfVectorizer(analyzer="word", ngram_range=(1, 2))
    else:
        vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))

    return Pipeline([
        ("tfidf", vectorizer),
        ("clf", LogisticRegression(
            max_iter=2000, class_weight="balanced", random_state=SEED
        )),
    ])


def evaluate(kind, train_text, train_y, test_text, test_y):
    model = make_model(kind)
    model.fit(train_text, train_y)
    pred = model.predict(test_text)
    return (
        accuracy_score(test_y, pred),
        f1_score(test_y, pred, average="macro", zero_division=0),
    )


def summarize(scores):
    acc = [s[0] for s in scores]
    f1 = [s[1] for s in scores]
    return np.mean(acc), np.std(acc), np.mean(f1)


def main():
    df = pd.read_csv(DATA_FILE).dropna(
        subset=["normalized_text", TARGET, "language_type"]
    ).reset_index(drop=True)

    english = df[df["language_type"] == "English"].reset_index(drop=True)
    mixed_languages = [
        lang for lang in sorted(df["language_type"].unique()) if lang != "English"
    ]

    splitter = RepeatedStratifiedKFold(
        n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=SEED
    )

    rows = []

    for kind in ["word", "char"]:
        # Reference: English trained on English (cross-validated)
        scores = []
        for tr, te in splitter.split(english["normalized_text"], english[TARGET]):
            scores.append(evaluate(
                kind,
                english.loc[tr, "normalized_text"], english.loc[tr, TARGET],
                english.loc[te, "normalized_text"], english.loc[te, TARGET],
            ))
        acc, std, f1 = summarize(scores)
        rows.append([kind, "English", "English only (own CV, reference)", acc, std, f1])

        # Code-mixed languages: the SAME test folds are used for all three
        # training conditions, so the comparison is fair.
        for lang in mixed_languages:
            sub = df[df["language_type"] == lang].reset_index(drop=True)
            results = {
                "English only": [],
                "Same language only": [],
                "English + same language": [],
            }

            for tr, te in splitter.split(sub["normalized_text"], sub[TARGET]):
                test_text = sub.loc[te, "normalized_text"]
                test_y = sub.loc[te, TARGET]

                own_text = sub.loc[tr, "normalized_text"]
                own_y = sub.loc[tr, TARGET]

                results["English only"].append(evaluate(
                    kind, english["normalized_text"], english[TARGET],
                    test_text, test_y))
                results["Same language only"].append(evaluate(
                    kind, own_text, own_y, test_text, test_y))
                results["English + same language"].append(evaluate(
                    kind,
                    pd.concat([english["normalized_text"], own_text]),
                    pd.concat([english[TARGET], own_y]),
                    test_text, test_y))

            for condition, scores in results.items():
                acc, std, f1 = summarize(scores)
                rows.append([kind, lang, condition, acc, std, f1])

    table = pd.DataFrame(
        rows,
        columns=["features", "test_language", "training_data",
                 "accuracy", "accuracy_std", "macro_f1"],
    )
    table.to_csv(RESULT_FILE, index=False)

    print(f"\nTARGET: {TARGET}  |  {N_SPLITS}-fold x {N_REPEATS} repeats\n")
    for kind in ["word", "char"]:
        label = "WORD TF-IDF (1-2 grams)" if kind == "word" else "CHARACTER TF-IDF (3-5 grams)"
        print(f"=== {label} + Logistic Regression ===")
        part = table[table["features"] == kind]
        for _, r in part.iterrows():
            print(f"{r['test_language']:<18} | {r['training_data']:<32} | "
                  f"acc {r['accuracy']:.1%} (+/- {r['accuracy_std']:.1%}) | "
                  f"macro-F1 {r['macro_f1']:.2f}")
        print()

    print(f"Saved results to: {RESULT_FILE}")


if __name__ == "__main__":
    main()