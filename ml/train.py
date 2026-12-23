"""Train ReadMate's English sentence-difficulty model.

python ml/train.py               compare models on validation data, save the best
python ml/train.py --final-test  also score the chosen model on the test set (do this ONCE, at the end)

The model estimates how complex a sentence is. It says nothing about the reader
and is not a dyslexia detector.
"""
import argparse
import json
import sys
import warnings
from pathlib import Path

import joblib
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml.features import LengthFeatures, ReadingFeatures, clean_lower, normalise  # noqa: E402

HERE = Path(__file__).resolve().parent
LABELS = ["lower", "moderate", "higher"]
SEED = 42


def to_label(level):
    """CEFR 1-6 -> A1/A2 lower, B1 moderate, B2/C1/C2 higher."""
    return "lower" if level <= 2 else "moderate" if level == 3 else "higher"


def load(split, exclude=()):
    """Return texts, labels (from the lower rating) and each rater's own label."""
    seen = {normalise(t).lower() for t in exclude}
    texts, y, raters = [], [], []
    for line in (HERE / "data" / f"wikiauto_{split}.txt").read_text(encoding="utf-8").splitlines():
        text, a, b = line.split("\t")
        key = normalise(text).lower()
        if key in seen:
            continue
        seen.add(key)
        a, b = int(a), int(b)
        texts.append(text)
        y.append(to_label(min(a, b)))
        raters.append((to_label(a), to_label(b)))
    return texts, np.array(y), raters


def logistic(C):
    return LogisticRegression(C=C, class_weight="balanced", max_iter=3000, random_state=SEED)


def tfidf():
    return TfidfVectorizer(preprocessor=clean_lower, ngram_range=(1, 2), min_df=2, sublinear_tf=True)


def candidates():
    models = {
        "baseline: most common class": DummyClassifier(strategy="most_frequent"),
        "baseline: sentence and word length": make_pipeline(LengthFeatures(), StandardScaler(), logistic(1)),
    }
    for C in (0.1, 0.3, 1, 3):
        models[f"TF-IDF (C={C})"] = make_pipeline(tfidf(), logistic(C))
        models[f"reading features (C={C})"] = make_pipeline(ReadingFeatures(), StandardScaler(), logistic(C))
        models[f"reading features + TF-IDF (C={C})"] = make_pipeline(
            make_union(make_pipeline(ReadingFeatures(), StandardScaler()), tfidf()), logistic(C))
    return models


def fit(model, texts, y):
    with warnings.catch_warnings():
        # scikit-learn 1.10+ renames C to alpha. C works up to 1.13 (see requirements.txt) and on older versions.
        warnings.filterwarnings("ignore", message="'C' was deprecated", category=FutureWarning)
        return model.fit(texts, y)


def macro_f1(y, pred):
    return f1_score(y, pred, labels=LABELS, average="macro", zero_division=0)


def evaluate(y, pred, raters):
    return {
        "macro_f1": macro_f1(y, pred),
        "accuracy": accuracy_score(y, pred),
        "matches_either_rater": float(np.mean([p in r for p, r in zip(pred, raters)])),
        "per_class": classification_report(y, pred, labels=LABELS, output_dict=True, zero_division=0),
        "confusion_matrix_rows_true_cols_predicted": confusion_matrix(y, pred, labels=LABELS).tolist(),
    }


def fast_macro_f1(y, pred):
    """Same value as macro_f1, without scikit-learn's per-call checks (used 2,000 times)."""
    f1 = []
    for label in LABELS:
        t, p = y == label, pred == label
        total = t.sum() + p.sum()
        f1.append(2 * (t & p).sum() / total if total else 0.0)
    return float(np.mean(f1))


def gain_interval(y, pred, base, n=1000):
    """95% bootstrap interval for the macro-F1 gain over a baseline."""
    rng = np.random.default_rng(SEED)
    gains = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        gains.append(fast_macro_f1(y[i], pred[i]) - fast_macro_f1(y[i], base[i]))
    return [float(v) for v in np.percentile(gains, [2.5, 97.5])]


def error_examples(texts, y, pred, n=10):
    """Errors sampled at random, so the list is not cherry-picked."""
    wrong = np.flatnonzero(y != pred)
    pick = np.random.default_rng(SEED).choice(wrong, min(n, len(wrong)), replace=False)
    return [{"text": normalise(texts[i]), "true": str(y[i]), "predicted": str(pred[i])} for i in pick]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--final-test", action="store_true")
    args = parser.parse_args()

    test_x, test_y, test_raters = load("test")
    dev_x, dev_y, dev_raters = load("dev", exclude=test_x)
    train_x, train_y, _ = load("train", exclude=test_x + dev_x)
    counts = {s: {l: int((y == l).sum()) for l in LABELS} for s, y in [("train", train_y), ("validation", dev_y)]}
    print("Class counts:", counts)

    fitted, preds, scores = {}, {}, {}
    print(f"\n{'model':42} macro-F1  accuracy  (validation)")
    for name, model in candidates().items():
        fitted[name] = fit(model, train_x, train_y)
        preds[name] = model.predict(dev_x)
        scores[name] = evaluate(dev_y, preds[name], dev_raters)
        print(f"{name:42} {scores[name]['macro_f1']:.3f}     {scores[name]['accuracy']:.3f}")

    best = max(scores, key=lambda n: scores[n]["macro_f1"])
    length = "baseline: sentence and word length"
    report = {
        "chosen_model": best,
        "class_counts": counts,
        "validation": scores[best],
        "macro_f1_gain_over_length_baseline_95ci": gain_interval(dev_y, preds[best], preds[length]),
        "all_validation_macro_f1": {n: s["macro_f1"] for n, s in scores.items()},
        "validation_errors": error_examples(dev_x, dev_y, preds[best]),
    }
    print("\nChosen:", best)
    print(classification_report(dev_y, preds[best], labels=LABELS, zero_division=0))
    print("Confusion matrix (rows true, columns predicted):", LABELS)
    print(np.array(scores[best]["confusion_matrix_rows_true_cols_predicted"]))
    print("Matches at least one rater: %.3f" % scores[best]["matches_either_rater"])
    print("Gain over length baseline, 95%% interval: %.3f to %.3f" % tuple(report["macro_f1_gain_over_length_baseline_95ci"]))

    out = HERE / "artifacts"
    out.mkdir(exist_ok=True)
    if args.final_test:
        pred = fitted[best].predict(test_x)
        final = {"chosen_model": best, **evaluate(test_y, pred, test_raters), "errors": error_examples(test_x, test_y, pred)}
        (out / "final_test.json").write_text(json.dumps(final, indent=2), encoding="utf-8")
        print("\nFINAL TEST macro-F1 %.3f, accuracy %.3f" % (final["macro_f1"], final["accuracy"]))
    else:
        print("\nTest set not scored. Use --final-test once, when the model is final.")
    joblib.dump(fitted[best], out / "text_complexity.joblib")
    (out / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
