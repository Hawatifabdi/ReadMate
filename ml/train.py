"""Train a baseline text-complexity classifier.

IMPORTANT:
- This tiny hand-labelled sample exists only to prove the training pipeline works.
- It is NOT a scientifically valid dyslexia dataset and must not be presented as one.
- Replace/expand it with a documented, appropriately licensed dataset and/or
  transparently labelled team-created examples. Report dataset size and limits.
"""
from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

DATA = [
    ("The cat sat on the mat.", "lower"),
    ("Mina opened the door.", "lower"),
    ("The bus arrived late.", "lower"),
    ("Please bring your book tomorrow.", "lower"),
    ("The plant needs water and sunlight.", "lower"),
    ("The child packed a bag for school.", "lower"),
    ("The dog ran across the garden.", "lower"),
    ("The committee postponed the meeting because several members were absent.", "higher"),
    ("Photosynthesis is the process by which plants convert light energy into chemical energy.", "higher"),
    ("Although the experiment produced inconsistent results, the researchers repeated the procedure.", "higher"),
    ("The consequences of deforestation include habitat loss and reduced biodiversity.", "higher"),
    ("The weather changed during the afternoon.", "moderate"),
    ("The student reviewed the chapter before the examination.", "moderate"),
    ("The team discussed the results of the experiment.", "moderate"),
    ("A distributed system consists of independent computers that communicate over a network.", "higher"),
]

def main():
    X, y = zip(*DATA)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=3000)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])
    model.fit(X, y)
    out = Path(__file__).resolve().parent / "artifacts"
    out.mkdir(exist_ok=True)
    joblib.dump(model, out / "text_complexity.joblib")
    print(f"Saved baseline model to {out / 'text_complexity.joblib'}")
    print("This is a pipeline smoke-test, not a valid research result.")

if __name__ == "__main__":
    main()
