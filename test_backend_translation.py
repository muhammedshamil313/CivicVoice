
from backend.translation import translate_to_english

complaints = [
    {
        "language": "malayalam",
        "text": "വെള്ളം മൂന്ന് ദിവസമായി വരുന്നില്ല"
    },
    {
        "language": "kannada",
        "text": "ಮೂರು ದಿನಗಳಿಂದ ನೀರು ಬರುತ್ತಿಲ್ಲ"
    },
    {
        "language": "tamil",
        "text": "மூன்று நாட்களாக தண்ணீர் வரவில்லை"
    },
    {
        "language": "english",
        "text": "There is no electricity in our area."
    }
]

for complaint in complaints:

    result = translate_to_english(
        complaint["text"],
        complaint["language"]
    )

    print("\nLanguage:", complaint["language"])
    print("Original:", complaint["text"])
    print("English:", result)

