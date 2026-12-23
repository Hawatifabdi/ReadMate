import json
import re
import time
from pathlib import Path

import pytest

from app.services.quiz_service import MONTHS, STOPWORDS, VAGUE, _stem, make_quiz

DATA = Path(__file__).parent / "data"
PASSAGES = [(language, p["topic"], p["text"])
            for name in ("quiz_passages.json", "quiz_passages_unseen.json")
            for language, group in json.loads((DATA / name).read_text(encoding="utf-8")).items() for p in group]


@pytest.mark.parametrize("language,topic,text", PASSAGES, ids=[f"{p[0]}-{p[1]}" for p in PASSAGES])
def test_questions_are_fair(language, topic, text):
    for q in make_quiz(text, language)["questions"]:
        options, answer = q["options"], q["options"][q["answer_index"]]
        assert q["evidence"] in text and answer in q["evidence"]
        assert q["prompt"].count("_____") == 1
        assert not re.search(rf"\b{re.escape(answer)}\b", q["prompt"]), "the answer is visible"
        assert len({o[0].isupper() for o in options}) == 1, "a capital letter gives it away"
        assert len({_stem(o) for o in options}) == len(options), "two forms of one word"
        assert answer.lower() not in STOPWORDS[language] | VAGUE[language] | MONTHS


def test_same_passage_gives_same_questions():
    language, _, text = PASSAGES[0]
    assert make_quiz(text, language) == make_quiz(text, language)


def test_a_or_an_does_not_give_the_answer_away():
    text = "The heart is a muscle that pumps blood. Blood carries oxygen to every organ. Arteries leave the heart."
    for q in make_quiz(text)["questions"]:
        if re.search(r"\ban? _____", q["prompt"]) and "a/an" not in q["prompt"]:
            assert len({o[0].lower() in "aeiou" for o in q["options"]}) == 1


def test_title_and_list_numbers_are_left_out():
    text = ("Types of rock\n1. Igneous rock forms when melted rock cools.\n2. Sedimentary rock forms when layers of "
            "sand are pressed.\n3. Metamorphic rock forms when heat changes other rocks.")
    questions = make_quiz(text)["questions"]
    assert len(questions) == 3
    assert all(q["prompt"].startswith("_____ rock forms") for q in questions)


@pytest.mark.parametrize("text", ["", "Hi.", "1963", "😀 😀 😀", "a a a a a a a.", "((( [ \\ * + ? .", "1. 2. 3."])
def test_unusable_text_gives_a_clear_error(text):
    with pytest.raises(ValueError):
        make_quiz(text)


def test_long_document_is_quick():
    sentence = "The {} farmer carried water from river number {} to the village before the market opened."
    text = " ".join(sentence.format("old" if i % 2 else "young", i) for i in range(5000))
    make_quiz(PASSAGES[0][2])  # load the word list first
    start = time.perf_counter()
    make_quiz(text)
    assert time.perf_counter() - start < 10
