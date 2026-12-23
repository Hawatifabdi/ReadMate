"""'Check your understanding': fill-the-gap questions built from the passage itself.

Works without AI or internet, in English and Swahili. It checks recall of the
wording, not deep understanding. AI-written questions can replace it later, but
must pass validate_questions() first.

How it works: find words we can be fairly sure are nouns, names or years, leave
one out of a sentence, and offer other words of the SAME kind as wrong choices.
There is no grammar library here, only simple rules, so some questions will
still be unclear. See docs/QUIZ_REVIEW.md.
"""
import random
import re

from wordfreq import zipf_frequency

from app.messages import message
from app.services.text_utils import split_sentences

# Function words: never used as answers, and used to spot the nouns next to them.
STOPWORDS = {
    "en": set("a about above across after again against all almost already also although always among an and "
              "another any are around as at away back be because became become been before behind being below "
              "between both but by can cannot could did do does down during each either enough even ever every "
              "few first for from had has have he her here him his how however i if in instead into is it its "
              "just known last less many may me might more most much must my near neither never next no not now of "
              "off often on once only or other our out over own per quite rather same second she should since "
              "so some sometimes soon still such than that the their them then there therefore these they "
              "this those through thus to together too under until up upon us usually very was we were what "
              "when where whether which while who whose why will with within without would yet you your".split()),
    "sw": set("lakini kwamba kwenye katika kuhusu baada kabla pamoja wakati ambao ambayo ambaye ambapo hivyo "
              "hiyo hizo huyo huko huku hapa hapo hawa hawo hayo haya hizi hiki hicho huo huu hii hili hilo "
              "sana zaidi kwa kila yake wake zake chake lake wao yao zao kama ndani nje juu chini pia tena bila "
              "hadi mpaka nyuma mbele ikiwa ili au na ni ya wa za la cha vya pa kwanza pili tatu mbili moja karibu mbali "
              "mara kisha basi bado tu si je yeye sisi ninyi wewe mimi wote yote zote vyote chochote yeyote "
              "wengi nyingi mengi mingi vingi wengine mengine nyingine mingine lingine kingine sababu ndio "
              "ndiyo ndiye kutoka kuwa kote kubwa dogo ndogo mdogo mkubwa mpya nzuri mbaya mrefu refu".split()),
}
# Real nouns, but too vague to make a useful question.
VAGUE = {
    "en": set("amount case example fact group kind lot number part place point problem reason result side thing "
              "time type use way year day hour minute week month".split()),
    "sw": set("aina kitu vitu jambo mambo mahali mfano sehemu muda siku saa mwaka miaka mwezi miezi "
              "mwanzoni mwishoni".split()),
}
MONTHS = set("january february march april may june july august september october november december monday "
             "tuesday wednesday thursday friday saturday sunday januari februari machi aprili mei juni julai "
             "agosti septemba oktoba novemba desemba jumatatu jumanne jumatano alhamisi ijumaa jumamosi "
             "jumapili".split())
# A noun usually follows one of these ("the heart", "of sand") ...
BEFORE_NOUN = {
    "en": set("a an the of in into from with by for its their his her our your this that these those each "
              "every between on at near".split()),
    "sw": set("ya wa za la cha vya na kwa katika kwenye kila".split()),
}
MANY_EN = set("many several few fewer some these those other two three four five six".split())
# ... and in Swahili comes before one of these ("moyo wa ...").
CONNECTORS_SW = set("ya wa za la cha vya".split())
NOUN_ENDINGS = re.compile(r"(?:tion|sion|ment|ness|ity|ance|ence|ship|ism)s?$")
NOT_NOUN_ENDINGS = re.compile(r"(?:ing|ed|ly|ous|ful|ive|able|ible|less)$")
# Swahili verbs: hu- habits, ku- infinitives, and subject + tense (a-li-, zi-na-, i-me- ...).
HABIT_SW = re.compile(r"^hu\w{3,}[aeiu]$")
VERB_SW = re.compile(r"^(?:ku\w{3,}|ha\w{4,}|(?:ni|u|a|tu|m|wa|i|li|ya|ki|vi|zi|ku|pa)"
                     r"(?:li|na|ta|me|ka|ki|po|si|nge|napo|cho|yo|lo|zo|vyo)\w{2,}[aeiu])$")

WORD = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
YEAR = re.compile(r"\b(?:1[5-9]\d\d|20\d\d)\b")
LIST_MARKER = re.compile(r"(?m)^[ \t]*(?:\d{1,2}[.)]|[-*•–])[ \t]+")
# A short first line without a full stop, such as a title.
HEADING = re.compile(r"\A(\s*(?:[^\s.!?]+[ \t]+){0,5}[^\s.!?]+)[ \t]*\r?\n(?=\s*[A-Z0-9])")
MAX_QUESTIONS = 3
WRONG_CHOICES = 3
MAX_SENTENCES = 150  # a long document is sampled, so the quiz stays quick


def _stem(word: str) -> str:
    """Rough key so that 'tomato' and 'tomatoes' count as the same word."""
    word = word.lower()
    for ending in ("ies", "es", "s", "y"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            word = word[:-len(ending)]
            break
    return word.rstrip("e")


def _is_plural(word: str) -> bool:
    return bool(re.search(r"[^sui]s$", word.lower()))


def _tokens(sentence: str) -> list:
    """Words with what surrounds them: (match, word, previous word, next word)."""
    found = list(WORD.finditer(sentence))
    out = []
    for i, m in enumerate(found):
        before = found[i - 1] if i and not sentence[found[i - 1].end():m.start()].strip() else None
        after = found[i + 1] if i + 1 < len(found) and not sentence[m.end():found[i + 1].start()].strip() else None
        out.append((m, m.group(), before.group().lower() if before else "", after.group().lower() if after else ""))
    return out


def _find_names(sentences: list) -> set:
    """Capitalised words that are not just starting a sentence, joined up: 'Jomo Kenyatta'."""
    names = set()
    for sentence in sentences:
        run = []
        for m, word, before, _ in _tokens(sentence) + [(None, "", "", "")]:
            capital = bool(m) and word[0].isupper() and word.lower() not in MONTHS and len(word) > 2
            if run and (not capital or not before):
                # A single word opening a sentence is capitalised anyway, so it proves nothing.
                if run[0].start() > 0 or len(run) > 1 and run[0].group().lower() not in STOPWORDS["en"]:
                    names.add(sentence[run[0].start():run[-1].end()])
                run = []
            if capital:
                run.append(m)
    return names


def _find_nouns(sentences: list, language: str, name_words: set) -> set:
    stop = STOPWORDS[language]
    nouns = set()
    for sentence in sentences:
        listed = ""  # the previous word, if it was a noun: "rivers, lakes and oceans"
        previous_end = 0
        for m, word, before, after in _tokens(sentence):
            key = word.lower()
            between = sentence[previous_end:m.start()].strip()
            previous_end = m.end()
            if key in ("and", "or", "na", "au"):
                continue
            joined = before in ("and", "or", "na", "au")
            # "vapour and rises": a noun and a verb, so both sides must agree on singular or plural.
            in_list = bool(listed) and (between == "," or joined) and (
                language == "sw" or _is_plural(listed) == _is_plural(key))
            listed = ""
            if len(key) < 4 or key in stop or key in name_words:
                continue
            ends_phrase = not after or after in stop
            if language == "sw":
                ends_phrase = ends_phrase or bool(HABIT_SW.match(after) or VERB_SW.match(after))
                is_noun = (not VERB_SW.match(key) and not HABIT_SW.match(key) and
                           (after in CONNECTORS_SW or (ends_phrase and before in BEFORE_NOUN["sw"]) or
                            (ends_phrase and in_list)))
            else:
                is_noun = bool(NOUN_ENDINGS.search(key)) or (
                    not NOT_NOUN_ENDINGS.search(key) and (
                        ends_phrase and (before in BEFORE_NOUN["en"] or in_list) or
                        before in MANY_EN and _is_plural(key)))
            if is_noun:
                nouns.add(key)
                listed = key
    return nouns


def _wrong_years(year: str, sentence: str, rng) -> list:
    options = [str(int(year) + d) for d in (-12, -9, -7, -5, -4, 3, 4, 6, 8, 11)]
    return rng.sample([y for y in options if y not in sentence], WRONG_CHOICES)


def _wrong_words(answer: str, pool: list, sentence: str, language: str, rng) -> list:
    """Other words of the same kind that are not in the sentence, closest in length first."""
    present = {_stem(w) for w in WORD.findall(sentence)}
    fair, stems = [], {_stem(answer)}

    def mismatch(word):
        return language == "en" and _is_plural(word) != _is_plural(answer)

    pool = sorted(pool)
    rng.shuffle(pool)
    for word in sorted(pool, key=lambda w: (mismatch(w), abs(len(w) - len(answer)) // 3)):
        if any(_stem(part) in present for part in WORD.findall(word)) or _stem(word) in stems:
            continue
        stems.add(_stem(word))
        fair.append(word)
    return fair[:WRONG_CHOICES]


def _find_types(sentences: list) -> set:
    """Words that each describe the same thing: 'igneous / sedimentary / metamorphic rock'."""
    before = {}
    for sentence in sentences:
        for _, word, _, after in _tokens(sentence):
            key = word.lower()
            if after and after not in STOPWORDS["en"] and key not in STOPWORDS["en"] and len(key) >= 4:
                before.setdefault(after, set()).add(key)
    return set().union(*(group for group in before.values() if len(group) >= 3))


def _candidates(sentences: list, language: str, rng) -> list:
    """Every gap we could make, best first: (score, sentence number, start, end, wrong choices)."""
    names = _find_names(sentences)
    name_words = {w.lower() for n in names for w in WORD.findall(n)}
    nouns = _find_nouns(sentences, language, name_words) - VAGUE[language]
    counts = {}
    for sentence in sentences:
        for word in WORD.findall(sentence):
            counts[_stem(word)] = counts.get(_stem(word), 0) + 1
    types = _find_types(sentences) - name_words if language == "en" else set()
    habits = {w.lower() for s in sentences for w in WORD.findall(s)
              if language == "sw" and HABIT_SW.match(w.lower()) and w.lower() not in STOPWORDS["sw"]}

    found = []
    for number, sentence in enumerate(sentences):
        stems = [_stem(w) for w in WORD.findall(sentence)]
        if len(stems) < 5 or not sentence.endswith((".", "!", "?", '"', "”")):
            continue  # headings and fragments
        for m in YEAR.finditer(sentence):
            found.append((3.0, number, m.start(), m.end(), _wrong_years(m.group(), sentence, rng)))
        for name in names:
            m = re.search(rf"\b{re.escape(name)}\b", sentence)
            if m and sentence.count(name) == 1:
                found.append((2.0, number, m.start(), m.end(),
                              _wrong_words(name, list(names), sentence, "names", rng)))
        for m in WORD.finditer(sentence):
            key = m.group().lower()
            if stems.count(_stem(key)) > 1:
                continue
            kind = types if key in types else nouns if key in nouns else habits if key in habits else None
            if kind is None:
                continue
            # Topic words tend to be repeated and, in English, less common in general.
            score = min(counts[_stem(key)], 3) * 0.4
            score += max(0.0, 6 - zipf_frequency(key, "en")) * 0.5 if language == "en" else min(len(key), 9) * 0.1
            score -= 1.0 if kind is habits else 0.0
            wrong = _wrong_words(key, list(kind), sentence, language, rng)
            if language == "en":  # a plural among singulars is easier to rule out
                score -= 0.4 * sum(_is_plural(w) != _is_plural(key) for w in wrong)
            found.append((score, number, m.start(), m.end(), wrong))
    found = [f for f in found if len(f[4]) >= 2]
    # Three wrong choices are better than two.
    return sorted(found, key=lambda f: (-(f[0] + 0.5 * len(f[4])), f[1], f[2]))


def _fallback(sentences: list, language: str, rng) -> list:
    """For passages where no safe gap exists: use the longest word in each sentence."""
    stop = STOPWORDS[language] | VAGUE[language] | MONTHS
    stop |= {w.lower() for name in _find_names(sentences) for w in WORD.findall(name)}
    # Seen without a capital somewhere, so a name that only opens a sentence is left out.
    words = {w for s in sentences for w in WORD.findall(s) if len(w) >= 5 and w.islower() and w not in stop}

    def ending(word):
        match = NOT_NOUN_ENDINGS.search(word.lower()) if language == "en" else None
        return match.group() if match else ""
    found = []
    for number, sentence in enumerate(sentences):
        options = [m for m in WORD.finditer(sentence) if m.group().lower() in words]
        if len(sentence.split()) < 5 or not options:
            continue
        best = max(options, key=lambda m: len(m.group()))
        alike = [w for w in words if ending(w) == ending(best.group())]
        wrong = _wrong_words(best.group().lower(), alike, sentence, language, rng)
        if len(wrong) >= 2:
            found.append((0.0, number, best.start(), best.end(), wrong))
    return found


def _question(sentence: str, start: int, end: int, wrong: list, rng) -> dict:
    answer = sentence[start:end]
    if start == 0:  # every choice gets a capital letter, so the answer does not stand out
        wrong = [w[0].upper() + w[1:] for w in wrong]
    choices = wrong + [answer]
    rng.shuffle(choices)
    before = sentence[:start]
    if len({c[0].lower() in "aeiou" for c in choices}) == 2:  # "a" or "an" would give the answer away
        before = re.sub(r"\b([Aa])n?\s+$", r"\1/\1n ", before)
    prompt = re.sub(r"\s+", " ", f"{before}_____{sentence[end:]}")
    return {"prompt": prompt, "options": choices, "answer_index": choices.index(answer), "evidence": sentence}


def make_quiz(text: str, language: str = "en") -> dict:
    language = "sw" if language == "sw" else "en"
    rng = random.Random(text)  # same passage gives the same questions
    sentences = split_sentences(LIST_MARKER.sub("\n\n", HEADING.sub(r"\1\n\n", text)))
    if len(sentences) > MAX_SENTENCES:
        sentences = [sentences[i] for i in sorted(rng.sample(range(len(sentences)), MAX_SENTENCES))]
    chosen, used_sentences, used_answers = [], set(), set()
    for _, number, start, end, wrong in _candidates(sentences, language, rng) or _fallback(sentences, language, rng):
        stem = _stem(sentences[number][start:end])
        if number in used_sentences or stem in used_answers:
            continue
        used_sentences.add(number)
        used_answers.add(stem)
        chosen.append((number, start, end, wrong))
        if len(chosen) == MAX_QUESTIONS:
            break
    if not chosen:
        raise ValueError(message("quiz_too_short", language))
    questions = [{"id": i, **_question(sentences[number], start, end, wrong, rng)}
                 for i, (number, start, end, wrong) in enumerate(sorted(chosen), 1)]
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
