"""Lightweight script-based language detection; not a substitute for an NLP model."""
import re

_LANGS = {
    "pa": re.compile(r"[\u0A00-\u0A7F]"),
    "hi": re.compile(r"[\u0900-\u097F]"),
    "bn": re.compile(r"[\u0980-\u09FF]"),
    "gu": re.compile(r"[\u0A80-\u0AFF]"),
    "ta": re.compile(r"[\u0B80-\u0BFF]"),
    "te": re.compile(r"[\u0C00-\u0C7F]"),
    "kn": re.compile(r"[\u0C80-\u0CFF]"),
    "ml": re.compile(r"[\u0D00-\u0D7F]"),
    "ar": re.compile(r"[\u0600-\u06FF]"),
    "ru": re.compile(r"[\u0400-\u04FF]"),
    "zh": re.compile(r"[\u4E00-\u9FFF]"),
    "ja": re.compile(r"[\u3040-\u30FF]"),
    "ko": re.compile(r"[\uAC00-\uD7AF]"),
}

def detect_language(text: str) -> str:
    for code, pattern in _LANGS.items():
        if pattern.search(text):
            return code
    # Roman Punjabi is ambiguous with Hindi/English; detect only common markers.
    low = f" {text.lower()} "
    if any(x in low for x in (" veere ", " ki haal ", " tusi ", " kivein ", " mainu ", " haan ", " hai ji ")):
        return "pa-Latn"
    return "en" if text.strip() else "und"
