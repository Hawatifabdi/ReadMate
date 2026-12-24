from spellchecker import SpellChecker

from app.messages import message

_spell = SpellChecker()  # English only: pyspellchecker ships no Swahili dictionary
PUNCTUATION = ".,;:!?\"'()[]“”‘’"


def suggest_spelling(word: str, language: str = "en") -> dict:
    """Return dictionary-based suggestions; this is assistance, not a guarantee."""
    cleaned = word.strip().strip(PUNCTUATION)
    if not cleaned or len(cleaned.split()) != 1:
        raise ValueError(message("one_word", language))
    if language == "sw":
        return {"word": cleaned, "is_correct": None, "suggestions": [],
                "notice": "Ukaguzi wa tahajia wa Kiswahili bado haupatikani. Unaweza kusikia neno likitamkwa."}
    candidates = _spell.candidates(cleaned) or []
    correction = _spell.correction(cleaned)
    suggestions = [w for w in sorted(candidates, key=lambda w: (w != correction, w))
                   if w.lower() != cleaned.lower()]
    return {"word": cleaned, "is_correct": cleaned.lower() in _spell, "suggestions": suggestions[:5],
            "notice": "Suggestions may be imperfect. Check the word in context."}
