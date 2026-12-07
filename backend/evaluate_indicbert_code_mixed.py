
import pandas as pd
import torch

from transformers import AutoTokenizer, AutoModel
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Configuration
MODEL_NAME = "ai4bharat/IndicBERTv2-MLM-only"
DATASET_PATH = "data/grievances_labeling.csv"

DEVICE = torch.device("cpu")
MAX_LENGTH = 128
BATCH_SIZE = 8

# Load only genuine Hindi-English and Malayalam-English complaints
df = pd.read_csv(DATASET_PATH)

df = df[
    df["text_type"].isin(["Hindi-English", "Malayalam-English"])
].dropna(subset=["complaint_text", "department"]).copy()

texts = df["complaint_text"].astype(str).tolist()
labels = df["department"].astype(str).tolist()

label_encoder = LabelEncoder()
y = label_encoder.fit_transform(labels)

print("Code-mixed complaints:", len(texts))
print("Departments:", list(label_encoder.classes_))

# Load IndicBERT
print("\nLoading IndicBERT...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME)

model.to(DEVICE)
model.eval()

print("IndicBERT loaded successfully.")

# Generate embeddings
def create_embeddings(text_list):
    all_embeddings = []

    for start in range(0, len(text_list), BATCH_SIZE):
        batch_texts = text_list[start:start + BATCH_SIZE]

        inputs = tokenizer(
            batch_texts,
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

            embeddings = summed / counts

        all_embeddings.append(embeddings.cpu())

        print(
            f"Processed {min(start + BATCH_SIZE, len(text_list))}"
            f"/{len(text_list)} complaints"
        )

    return torch.cat(all_embeddings).numpy()


print("\nCreating IndicBERT embeddings...")
X = create_embeddings(texts)

print("Embedding shape:", X.shape)

# Three-fold stratified cross-validation
cv = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

classifier = LogisticRegression(
    max_iter=2000,
    class_weight="balanced"
)

print("\nEvaluating IndicBERT...")

fold_scores = cross_val_score(
    classifier, X, y, cv=cv
)

predictions = cross_val_predict(
    classifier, X, y, cv=cv
)

print("\n========== INDICBERT CODE-MIXED RESULTS ==========")

print("\nFold accuracies:")
print(fold_scores)

print(
    "\nMean accuracy:",
    round(fold_scores.mean() * 100, 2),
    "%"
)

print(
    "\nOverall accuracy:",
    round(accuracy_score(y, predictions) * 100, 2),
    "%"
)

print("\nClassification report:")
print(
    classification_report(
        y,
        predictions,
        labels=range(len(label_encoder.classes_)),
        target_names=label_encoder.classes_,
        zero_division=0
    )
)

print("\nConfusion matrix:")
print(
    confusion_matrix(
        y,
        predictions,
        labels=range(len(label_encoder.classes_))
    )
)

print("\nIndicBERT code-mixed evaluation completed.")
