
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from IndicTransToolkit.processor import IndicProcessor

# Model location
MODEL_PATH = "models/indictrans2"

print("Loading IndicTrans2...")

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True,
    local_files_only=True
)

# Load model
model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True,
    local_files_only=True,
    torch_dtype=torch.float32,
    use_safetensors=True
)

model.eval()
torch.set_num_threads(2)

# Initialize processor
processor = IndicProcessor(inference=True)

print("Model loaded successfully!")


# Supported language codes
LANGUAGES = {
    "malayalam": "mal_Mlym",
    "kannada": "kan_Knda",
    "tamil": "tam_Taml"
}


def translate_to_english(text, language):

    if language not in LANGUAGES:
        raise ValueError("Unsupported language: " + language)

    source_language = LANGUAGES[language]
    target_language = "eng_Latn"

    # Preprocess complaint
    batch = processor.preprocess_batch(
        [text],
        src_lang=source_language,
        tgt_lang=target_language
    )

    # Tokenize
    inputs = tokenizer(
        batch,
        truncation=True,
        padding="longest",
        return_tensors="pt"
    )

    # Generate translation
    with torch.no_grad():
        generated_tokens = model.generate(
            **inputs,
            max_length=256,
            num_beams=5
        )

    # Decode
    translations = tokenizer.batch_decode(
        generated_tokens,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=True
    )

    # Postprocess
    result = processor.postprocess_batch(
        translations,
        lang=target_language
    )

    return result[0]


# Test complaints
test_cases = [
    {
        "language": "malayalam",
        "complaint": "വെള്ളം മൂന്ന് ദിവസമായി വരുന്നില്ല"
    },
    {
        "language": "kannada",
        "complaint": "ಮೂರು ದಿನಗಳಿಂದ ನೀರು ಬರುತ್ತಿಲ್ಲ"
    },
    {
        "language": "tamil",
        "complaint": "மூன்று நாட்களாக தண்ணீர் வரவில்லை"
    }
]


# Run tests
for test in test_cases:

    print("\n" + "=" * 50)
    print("Language:", test["language"])
    print("Original complaint:", test["complaint"])

    try:
        translated = translate_to_english(
            test["complaint"],
            test["language"]
        )

        print("English translation:", translated)

    except Exception as error:
        print("Translation failed:", error)
