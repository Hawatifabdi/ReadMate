"""User-facing server messages. Swahili wording needs review by a fluent speaker."""

LANGUAGES = ("en", "sw")

MESSAGES = {
    "need_text": {"en": "Please provide some text.", "sw": "Tafadhali weka maandishi."},
    "bad_task": {"en": "Unsupported task.", "sw": "Kazi hii haitumiki."},
    "need_question": {"en": "Please ask a question.", "sw": "Tafadhali uliza swali."},
    "need_word": {"en": "Enter a word to check.", "sw": "Weka neno la kukagua."},
    "one_word": {"en": "Enter one word at a time.", "sw": "Weka neno moja kwa wakati."},
    "need_file": {"en": "Choose a .txt or .pdf file.", "sw": "Chagua faili ya .txt au .pdf."},
    "no_text_in_file": {
        "en": "No selectable text was found. Scanned PDFs need OCR, which is not included.",
        "sw": "Hakuna maandishi yaliyopatikana. PDF zilizopigwa picha zinahitaji OCR, ambayo haijajumuishwa.",
    },
    "bad_pdf": {
        "en": "This PDF could not be read. It may be damaged or password-protected.",
        "sw": "PDF hii haikuweza kusomwa. Huenda imeharibika au ina nenosiri.",
    },
    "quiz_too_short": {
        "en": "Add a longer passage to make practice questions.",
        "sw": "Ongeza maandishi marefu zaidi ili kupata maswali ya mazoezi.",
    },
    "ai_not_ready": {"en": "The AI service is not connected yet.", "sw": "Huduma ya AI bado haijaunganishwa."},
    "ai_failed": {
        "en": "The AI service could not complete this request.",
        "sw": "Huduma ya AI haikuweza kukamilisha ombi hili.",
    },
}


def message(key: str, language: str = "en") -> str:
    return MESSAGES[key]["sw" if language == "sw" else "en"]
