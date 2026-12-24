import io

import pytest

from app import create_app
from app.services.quiz_service import make_quiz
from app.services.text_utils import split_sentences

EN = ("Plants capture sunlight using chlorophyll inside their leaves. Roots absorb water from the soil. "
      "Photosynthesis produces glucose and releases oxygen into the atmosphere.")
SW = ("Mimea hutumia mwanga wa jua kutengeneza chakula chake. Mizizi hufyonza maji kutoka kwenye udongo. "
      "Majani hutoa hewa ya oksijeni ambayo binadamu huvuta.")


@pytest.fixture
def client():
    return create_app().test_client()


@pytest.mark.parametrize("language,text", [("en", EN), ("sw", SW)])
def test_quiz_answers_come_from_passage(language, text):
    quiz = make_quiz(text, language)
    assert 1 <= len(quiz["questions"]) <= 3
    for q in quiz["questions"]:
        assert q["evidence"] in text and "_____" in q["prompt"]
        assert q["options"][q["answer_index"]] in q["evidence"]


def test_quiz_too_short_is_clear_in_swahili(client):
    response = client.post("/api/quiz", json={"text": "Habari.", "language": "sw"})
    assert response.status_code == 400 and "maandishi" in response.json["error"]


def test_swahili_errors_and_limits(client):
    assert client.post("/api/analyse", json={"language": "sw"}).json["error"].startswith("Tafadhali")
    analysed = client.post("/api/analyse", json={"text": SW, "language": "sw"}).json
    assert analysed["model_status"] == "unsupported_language"
    spelled = client.post("/api/spelling", json={"word": "mimea", "language": "sw"}).json
    assert spelled["is_correct"] is None


def test_mock_ai_replies_in_chosen_language(client, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")
    response = client.post("/api/assist", json={"text": SW, "task": "summary", "language": "sw"})
    assert response.status_code == 200 and response.json["result"].startswith("[MFANO]")


def test_voice_question_needs_question(client):
    assert client.post("/api/assist", json={"text": EN, "task": "voice_question"}).status_code == 400


@pytest.mark.parametrize("word", ["qzxqzxqzxqzx", "hello,", "12345"])
def test_spelling_never_crashes(client, word):
    assert client.post("/api/spelling", json={"word": word}).status_code == 200


@pytest.mark.parametrize("body", [[1], {"text": 5}])
def test_wrong_json_types(client, body):
    assert client.post("/api/analyse", json=body).status_code == 400


def test_bad_pdf_and_large_file(client):
    bad = client.post("/api/documents/extract", data={"file": (io.BytesIO(b"nope"), "a.pdf")})
    assert bad.status_code == 400 and "error" in bad.json
    big = client.post("/api/documents/extract", data={"file": (io.BytesIO(b"a" * 11_000_000), "a.txt")})
    assert big.status_code == 413 and "error" in big.json


def test_sentence_splitting():
    assert split_sentences("Dr. Otieno paid 3.5 dollars on Jan. 4. It rained!") == [
        "Dr. Otieno paid 3.5 dollars on Jan. 4.", "It rained!"]
