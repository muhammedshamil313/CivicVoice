#Connecting translation, classification and priority scoring
from pathlib import Path
import re
import joblib

from backend.translation import translate_to_english
from backend.priority_extraction import extract_priority_signals
from backend.priority_scoring import calculate_priority


# -----------------------------------------
# PROJECT CONFIGURATION
# -----------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

MODEL_FILE = PROJECT_DIR / "models" / "department_classifier_translation.joblib"

# Load the trained department classifier
if not MODEL_FILE.exists():
    raise FileNotFoundError(
        f"Department model not found: {MODEL_FILE}"
    )

department_model = joblib.load(MODEL_FILE)


# -----------------------------------------
# TEXT NORMALIZATION
# -----------------------------------------

def normalize_text(text):
    """Use the same normalization used during model training."""

    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)

    return text


# -----------------------------------------
# MAIN GRIEVANCE PROCESSING
# -----------------------------------------



def process_grievance(complaint, language):

    if not isinstance(complaint, str) or not complaint.strip():
        raise ValueError("Complaint cannot be empty.")

    # Step 1: Normalize the original complaint
    original_normalized_text = normalize_text(complaint)

    # Step 2: Translate complaint into English
    english_text = translate_to_english(
        complaint,
        language
    )

    # Step 3: Normalize translated English text
    translated_normalized_text = normalize_text(english_text)

    # Step 4: Predict department using translated English text
    predicted_department = department_model.predict(
        [translated_normalized_text]
    )[0]

    # Step 5: Extract priority signals from English text
    priority_signals = extract_priority_signals(
        translated_normalized_text
    )

    # Step 6: Calculate priority
    priority_result = calculate_priority(
        priority_signals
    )

    # Step 7: Return complete result
    return {
        "original_text": complaint,
        "language": language,
        "normalized_text": original_normalized_text,
        "translated_text": english_text,
        "translated_normalized_text": translated_normalized_text,
        "predicted_department": predicted_department,
        "priority_signals": priority_signals,
        **priority_result
    }
