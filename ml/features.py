"""Text clean-up and features. The saved model imports this file, so keep it with the model."""
import re
from functools import lru_cache

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from wordfreq import zipf_frequency

WORD = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*")
BRACKETS = {"-LRB-": "(", "-RRB-": ")", "-LSB-": "[", "-RSB-": "]"}


@lru_cache(maxsize=20000)
def normalise(text):
    """Make dataset text ("age of 91 .") and typed text ("age of 91.") look the same."""
    for token, mark in BRACKETS.items():
        text = text.replace(token, mark)
    text = text.replace("``", '"').replace("''", '"').replace("\u2019", "'")
    text = re.sub(r"\s+([.,;:!?%)\]])", r"\1", text)
    text = re.sub(r"([(\[])\s+", r"\1", text)
    text = re.sub(r"\s+('(?:s|re|ve|ll|d|m)\b|n't\b)", r"\1", text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip()


def clean_lower(text):
    return normalise(text).lower()


def syllables(word):
    """Rough English syllable estimate."""
    word = word.lower()
    count = len(re.findall(r"[aeiouy]+", word))
    if word.endswith("e") and not word.endswith("le") and count > 1:
        count -= 1
    return max(count, 1)


class LengthFeatures(TransformerMixin, BaseEstimator):
    """Baseline features: words per sentence and letters per word."""

    def fit(self, X, y=None):
        self.n_features_in_ = 1
        return self

    def transform(self, X):
        rows = []
        for text in X:
            words = WORD.findall(normalise(text))
            rows.append([len(words), np.mean([len(w) for w in words]) if words else 0.0])
        return np.array(rows, dtype=float)


@lru_cache(maxsize=20000)
def reading_row(text):
    """The numbers behind ReadingFeatures for one text, in the order of its names."""
    text = normalise(text)
    words = WORD.findall(text)
    if not words:
        return (0.0,) * len(ReadingFeatures.names)
    lengths = [len(w) for w in words]
    syll = [syllables(w) for w in words]
    freq = [zipf_frequency(w, "en") for w in words]
    return (
        len(words), np.mean(lengths), np.log1p(len(words)), max(lengths), np.mean(syll),
        np.mean([s >= 3 for s in syll]), text.count(","), len(re.findall(r'[;:()"]', text)),
        np.mean(freq), min(freq), np.mean([f < 4 for f in freq]),
    )


class ReadingFeatures(LengthFeatures):
    """Length, syllables, punctuation and how common the words are in English."""

    names = ["words", "letters_per_word", "log_words", "longest_word", "syllables_per_word",
             "long_word_share", "commas", "other_punctuation", "mean_word_frequency",
             "rarest_word_frequency", "rare_word_share"]

    def transform(self, X):
        return np.array([reading_row(text) for text in X], dtype=float)
