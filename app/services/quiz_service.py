"""'Check your understanding': fill-the-gap questions built from the passage itself.

Works without AI or internet, in English and Swahili. It checks recall of the
wording, not deep understanding. AI-written questions can replace it later, but
must pass validate_questions() first.
"""
import random
import re

from app.messages import message
from app.services.text_utils import split_sentences

STOPWORDS = {
    "en": set("about after again also because been before being between could does from have here into "
              "just more most much only other over should some such than that their them then there these "
              "they this those through under very were what when where which while will with would your".split()),
    "sw": set("lakini kwamba kwenye katika kuhusu baada kabla pamoja wakati ambao ambayo ambaye hivyo hiyo "
              "hizo huyo hawa hapo sana zaidi kwa kila yake wake zake chake lake yao wao zao kama ndani juu "
              "chini pia tena bila hadi mpaka ikiwa ili au na ni ya wa za la cha vya".split()),
}
WORD = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
MAX_QUESTIONS = 3


def _keywords(text: str, language: str) -> list:
    stop = STOPWORDS["sw" if language == "sw" else "en"]
    seen, words = set(), []
    for word in WORD.findall(text):
        key = word.lower()
        if len(key) >= 5 and key not in stop and key not in seen:
            seen.add(key)
            words.append(word)
    return words


def make_quiz(text: str, language: str = "en") -> dict:
    pool = _keywords(text, language)
    rng = random.Random(text)  # same passage gives the same questions
    questions, used = [], set()
    sentences = split_sentences(text)
    rng.shuffle(sentences)
    for sentence in sentences:
        options = [w for w in _keywords(sentence, language) if w.lower() not in used]
        if len(sentence.split()) < 5 or not options:
            continue
        answer = max(options, key=len)
        present = {w.lower() for w in WORD.findall(sentence)}
        others = [w for w in pool if w.lower() not in present]
        if len(others) < 2:
            continue
        choices = rng.sample(others, min(3, len(others))) + [answer]
        rng.shuffle(choices)
        gap = re.sub(rf"\b{re.escape(answer)}\b", "_____", sentence)
        questions.append({"id": len(questions) + 1, "prompt": gap, "options": choices,
                          "answer_index": choices.index(answer), "evidence": sentence})
        used.add(answer.lower())
        if len(questions) == MAX_QUESTIONS:
            break
    if not questions:
        raise ValueError(message("quiz_too_short", language))
    return {"source": "passage", "language": language, "questions": validate_questions(questions)}


def validate_questions(questions: list) -> list:
    """Reject malformed questions, whether built here or returned by an AI provider."""
    for q in questions:
        options = q.get("options")
        if not (isinstance(q.get("prompt"), str) and isinstance(q.get("evidence"), str)
                and isinstance(options, list) and len(options) >= 3
                and len({str(o).lower() for o in options}) == len(options)
                and isinstance(q.get("answer_index"), int) and 0 <= q["answer_index"] < len(options)):
            raise ValueError("Invalid quiz question.")
    return questions
