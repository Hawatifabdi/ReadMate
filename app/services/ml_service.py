from functools import lru_cache
from pathlib import Path

import joblib

from app.services.text_utils import split_sentences

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "artifacts" / "text_complexity.joblib"


@lru_cache(maxsize=1)
def _load_model(modified: int):
    """Load the model once; load it again only if the file changes."""
    return joblib.load(MODEL_PATH)


def _label(sentence: str, label) -> str:
    # List numbers such as "1." contain no words, so there is nothing to estimate.
    return str(label) if any(c.isalpha() for c in sentence) else "unknown"


def analyse_text(text: str, language: str = "en") -> dict:
    sentences = split_sentences(text) or [text.strip()]
    unknown = [{"text": s, "label": "unknown"} for s in sentences]
    if language != "en":
        return {"model_status": "unsupported_language",
                "message": "Makadirio ya ugumu yanapatikana kwa Kiingereza pekee.", "sentences": unknown}
    if not MODEL_PATH.exists():
        return {"model_status": "not_trained", "message": "Train the model with python ml/train.py.",
                "sentences": unknown}
    labels = _load_model(MODEL_PATH.stat().st_mtime_ns).predict(sentences)
    return {"model_status": "loaded",
            "notice": "Complexity estimate only. It does not identify or diagnose dyslexia.",
            "sentences": [{"text": s, "label": _label(s, label)} for s, label in zip(sentences, labels)]}
