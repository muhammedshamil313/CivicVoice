from pathlib import Path
from functools import lru_cache

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "indictrans2"

SOURCE_LANGUAGES = {
    "malayalam": "mal_Mlym",
    "tamil": "tam_Taml"
}

TARGET_LANGUAGE = "eng_Latn"


@lru_cache(maxsize=1)
def load_translation_model():

    if not MODEL_PATH.exists():
        raise ValueError(
            "Local translation model is unavailable."
        )

    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    from IndicTransToolkit.processor import IndicProcessor

    torch.set_num_threads(2)

    tokenizer = AutoTokenizer.from_pretrained(
        str(MODEL_PATH),
        trust_remote_code=True,
        local_files_only=True
    )

    model = AutoModelForSeq2SeqLM.from_pretrained(
        str(MODEL_PATH),
        trust_remote_code=True,
        local_files_only=True
    )

    model.eval()

    processor = IndicProcessor(inference=True)

    return tokenizer, model, processor


def translate_to_english(text, language):

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Complaint text cannot be empty.")

    language = language.strip().lower()

    aliases = {
        "mal_mlym": "malayalam",
        "tam_taml": "tamil",
        "eng_latn": "english"
    }

    language = aliases.get(language, language)

    if language == "english":
        return text.strip()

    if language not in SOURCE_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    tokenizer, model, processor = load_translation_model()

    import torch

    batch = processor.preprocess_batch(
        [text.strip()],
        src_lang=SOURCE_LANGUAGES[language],
        tgt_lang=TARGET_LANGUAGE
    )

    inputs = tokenizer(
        batch,
        truncation=True,
        padding="longest",
        return_tensors="pt"
    )

    with torch.no_grad():
        generated_tokens = model.generate(
            **inputs,
            max_length=256,
            num_beams=5
        )

    translations = tokenizer.batch_decode(
        generated_tokens,
        skip_special_tokens=True
    )

    result = processor.postprocess_batch(
        translations,
        lang=TARGET_LANGUAGE
    )

    return result[0]