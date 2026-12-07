
import os
import joblib
import pandas as pd
import torch

from transformers import AutoTokenizer, AutoModel
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


# 1. Configuration
MODEL_NAME = "ai4bharat/IndicBERTv2-MLM-only"
DATASET_PATH = "data/grievances.csv"
OUTPUT_PATH = "models/indicbert_classifier.joblib"

DEVICE = torch.device("cpu")
MAX_LENGTH = 128
BATCH_SIZE = 8


# 2. Load dataset
df = pd.read_csv(DATASET_PATH)

df = df.dropna(subset=["complaint_text", "department"])

texts = df["complaint_text"].astype(str).tolist()
labels = df["department"].astype(str).tolist()

label_encoder = LabelEncoder()
encoded_labels = label_encoder.fit_transform(labels)

print("Dataset loaded:", len(texts))
print("Departments:", list(label_encoder.classes_))


# 3. Load IndicBERT
print("\nLoading IndicBERT...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME)

model.to(DEVICE)
model.eval()

print("IndicBERT loaded successfully.")


# 4. Convert text into embeddings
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

        inputs = {key: value.to(DEVICE) for key, value in inputs.items()}

        with torch.no_grad():
            outputs = model(**inputs)

            # Mean pooling using the attention mask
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
y = encoded_labels

print("Embedding shape:", X.shape)


# 5. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# 6. Train classifier
print("\nTraining Logistic Regression classifier...")

classifier = LogisticRegression(
    max_iter=2000,
    class_weight="balanced"
)

classifier.fit(X_train, y_train)


# 7. Evaluate model
predictions = classifier.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\n========== INDICBERT RESULTS ==========")
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions,
        labels=range(len(label_encoder.classes_)),
        target_names=label_encoder.classes_,
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))


# 8. Save model and supporting information
os.makedirs("models", exist_ok=True)

joblib.dump(
    {
        "classifier": classifier,
        "label_encoder": label_encoder,
        "model_name": MODEL_NAME,
        "max_length": MAX_LENGTH
    },
    OUTPUT_PATH
)

print("\nSaved classifier to:", OUTPUT_PATH)
