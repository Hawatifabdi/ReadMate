import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from app import create_app
from app.services.ml_service import MODEL_PATH
from ml import train
from ml.features import ReadingFeatures, normalise

ROOT = Path(__file__).resolve().parents[1]
needs_model = pytest.mark.skipif(not MODEL_PATH.exists(), reason="run python ml/train.py first")


def test_label_mapping():
    assert [train.to_label(i) for i in range(1, 7)] == ["lower"] * 2 + ["moderate"] + ["higher"] * 3


def test_dataset_and_typed_text_match():
    assert normalise("He did n't go -LRB- at 91 -RRB- .") == "He didn't go (at 91)."
    a, b = ReadingFeatures().transform(["It 's old , but good .", "It's old, but good."])
    assert np.array_equal(a, b)


def test_no_sentence_is_shared_between_splits():
    test_x, _, _ = train.load("test")
    dev_x, _, _ = train.load("dev", exclude=test_x)
    train_x, _, _ = train.load("train", exclude=test_x + dev_x)
    keys = [normalise(t).lower() for t in test_x + dev_x + train_x]
    assert len(keys) == len(set(keys))


@needs_model
def test_analyse_labels_every_sentence():
    text = "The cat sat. Photosynthesis converts light energy into chemical energy stored in glucose. 1. 😀!"
    data = create_app().test_client().post("/api/analyse", json={"text": text}).json
    assert data["model_status"] == "loaded" and "dyslexia" in data["notice"]
    assert [s["label"] for s in data["sentences"]] == ["lower", "higher", "unknown", "unknown"]


@needs_model
def test_saved_model_loads_when_only_the_app_is_running():
    code = "from app.services.ml_service import analyse_text; print(analyse_text('The cat sat.')['sentences'][0]['label'])"
    run = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() in train.LABELS
