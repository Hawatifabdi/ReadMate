from pathlib import Path
import joblib

from app.services.text_utils import split_sentences

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "artifacts" / "text_complexity.joblib"


def analyse_text(text: str, language: str = "en") -> dict:
    sentences = split_sentences(text) or [text.strip()]
    unknown = [{"text": s, "label": "unknown"} for s in sentences]
    if language != "en":
        return {"model_status": "unsupported_language",
                "message": "Makadirio ya ugumu yanapatikana kwa Kiingereza pekee.", "sentences": unknown}
    if not MODEL_PATH.exists():
        return {"model_status": "not_trained", "message": "Train the model with python ml/train.py.",
                "sentences": unknown}
    labels = joblib.load(MODEL_PATH).predict(sentences)
    return {"model_status": "loaded",
            "notice": "Complexity estimate only. It does not identify or diagnose dyslexia.",
            "sentences": [{"text": s, "label": str(label)} for s, label in zip(sentences, labels)]}
