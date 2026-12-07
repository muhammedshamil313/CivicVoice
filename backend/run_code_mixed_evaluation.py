
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Load manually labelled dataset
df = pd.read_csv("data/grievances_labeling.csv")

# Keep only genuine Malayalam-English and Hindi-English records
df = df[df["text_type"].isin([
    "Malayalam-English",
    "Hindi-English"
])].copy()

X = df["complaint_text"].fillna("")
y = df["department"]

# TF-IDF character n-gram model
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5),
        min_df=1
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced"
    ))
])

# Three-fold stratified cross-validation
cv = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

predictions = cross_val_predict(model, X, y, cv=cv)
scores = cross_val_score(model, X, y, cv=cv)

print("CODE-MIXED DATASET:", len(df))
print("\nLANGUAGE DISTRIBUTION:")
print(df["text_type"].value_counts())

print("\nDEPARTMENT DISTRIBUTION:")
print(y.value_counts())

print("\nFOLD ACCURACIES:")
print(scores)

print("\nMEAN ACCURACY:", round(scores.mean() * 100, 2), "%")

print("\nCLASSIFICATION REPORT:")
print(classification_report(y, predictions, zero_division=0))

print("\nCONFUSION MATRIX:")
print(confusion_matrix(y, predictions))
