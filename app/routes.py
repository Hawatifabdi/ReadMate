from flask import Blueprint, jsonify, request

from app.messages import LANGUAGES, message
from app.services.ai_service import AIError, assist_text
from app.services.document_service import extract_document
from app.services.ml_service import analyse_text
from app.services.quiz_service import make_quiz
from app.services.spelling_service import suggest_spelling

bp = Blueprint("api", __name__, url_prefix="/api")
TASKS = {"simplify", "explain", "summary", "visual_outline", "voice_question", "define"}


def read_json() -> dict:
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def field(data: dict, name: str) -> str:
    value = data.get(name)
    return value.strip() if isinstance(value, str) else ""


def language_of(data) -> str:
    value = data.get("language")
    return value if value in LANGUAGES else "en"


def error(key: str, language: str, status: int = 400):
    return jsonify({"error": message(key, language)}), status


@bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "ReadMate"})


@bp.post("/analyse")
def analyse():
    data = read_json()
    language, text = language_of(data), field(data, "text")
    if not text:
        return error("need_text", language)
    return jsonify(analyse_text(text, language))


@bp.post("/assist")
def assist():
    data = read_json()
    language, text = language_of(data), field(data, "text")
    task, question = field(data, "task") or "simplify", field(data, "question")
    if not text:
        return error("need_text", language)
    if task not in TASKS:
        return error("bad_task", language)
    if task == "voice_question" and not question:
        return error("need_question", language)
    if task == "define" and not question:
        return error("need_word", language)
    try:
        return jsonify(assist_text(text, task, question=question, language=language))
    except AIError as exc:
        return error(exc.key, language, exc.status)
    except Exception:
        return error("ai_failed", language, 502)


@bp.post("/quiz")
def quiz():
    data = read_json()
    language, text = language_of(data), field(data, "text")
    if not text:
        return error("need_text", language)
    try:
        return jsonify(make_quiz(text, language))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@bp.post("/spelling")
def spelling():
    data = read_json()
    language, word = language_of(data), field(data, "word")
    if not word:
        return error("need_word", language)
    try:
        return jsonify(suggest_spelling(word, language))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@bp.post("/documents/extract")
def documents_extract():
    language = language_of(request.form)
    uploaded = request.files.get("file")
    if uploaded is None:
        return error("need_file", language)
    try:
        return jsonify(extract_document(uploaded.filename, uploaded.read(), language))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
