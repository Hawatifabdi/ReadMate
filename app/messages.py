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
    "ai_timeout": {
        "en": "The AI service took too long. Please try again.",
        "sw": "Huduma ya AI imechukua muda mrefu. Tafadhali jaribu tena.",
    },
    "ai_limit": {
        "en": "The AI usage limit has been reached. Wait a little and try again.",
        "sw": "Kikomo cha matumizi ya AI kimefikiwa. Subiri kidogo kisha ujaribu tena.",
    },
    "ai_setup": {
        "en": "The AI service is not set up correctly. Check the key and model name in .env.",
        "sw": "Huduma ya AI haijawekwa vizuri. Kagua ufunguo na jina la modeli katika .env.",
    },
    "ai_bad_reply": {
        "en": "The AI reply could not be used. Please try again.",
        "sw": "Jibu la AI halikuweza kutumika. Tafadhali jaribu tena.",
    },
    "ai_too_long": {
        "en": "This is too long for AI help. Use a shorter passage or question.",
        "sw": "Maandishi ni marefu mno kwa usaidizi wa AI. Tumia maandishi au swali fupi.",
    },
}


def message(key: str, language: str = "en") -> str:
    return MESSAGES[key]["sw" if language == "sw" else "en"]
