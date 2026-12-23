# Sentence-difficulty model report

Labels English sentences as **lower**, **moderate** or **higher** difficulty.
It describes the text, not the reader. It is **not a dyslexia detector**, and it does not work for Kiswahili.

## Rebuild it

Run `python ml/train.py`, then `pytest`. The code is in `ml/train.py` and `ml/features.py`; the app uses the model
through `app/services/ml_service.py`. The saved model is not in Git, so each person runs the training step once.

## Data

CEFR-SP, Wiki-Auto portion: https://github.com/yukiar/CEFR-SP (licence CC BY-SA 3.0).
Arase, Uchida and Kajiwara (2022), *CEFR-Based Sentence Difficulty Annotation and Assessment*, EMNLP 2022.
Full credit and licence notes: `ml/data/README.md`.

- Two English-education professionals rated each sentence from A1 to C2.
- We use the lower rating: A1-A2 = lower, B1 = moderate, B2-C2 = higher.
- We use the authors' train, validation and test files. Repeated sentences are removed.
- The files have no document IDs, so we could not check the split by source document ourselves.

| Split | Lower | Moderate | Higher |
|---|---|---|---|
| Train | 1041 | 2551 | 2397 |
| Validation | 69 | 258 | 374 |

## Validation results

| Model (best setting of each) | Macro-F1 | Accuracy |
|---|---|---|
| Baseline: most common class | 0.179 | 0.368 |
| Baseline: sentence and word length | 0.538 | 0.569 |
| TF-IDF + logistic regression | 0.504 | 0.578 |
| Reading features + logistic regression | 0.649 | 0.688 |
| **Reading features + TF-IDF + logistic regression (chosen)** | **0.668** | **0.702** |

Reading features are length, syllables, punctuation and how common each word is in English (`wordfreq`).
The gain over the length baseline is 0.130 macro-F1 (95% bootstrap interval 0.089 to 0.171).

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Lower | 0.53 | 0.72 | 0.61 |
| Moderate | 0.62 | 0.59 | 0.60 |
| Higher | 0.80 | 0.78 | 0.79 |

| True \ Predicted | Lower | Moderate | Higher |
|---|---|---|---|
| Lower | 50 | 18 | 1 |
| Moderate | 36 | 152 | 70 |
| Higher | 9 | 75 | 290 |

The prediction matches at least one of the two raters 81% of the time.
Training also saves ten randomly chosen errors in `ml/artifacts/metrics.json`.

**The test set has not been scored.** These validation scores were also used to choose the model, so they may be
slightly optimistic. Run `python ml/train.py --final-test` once, when the model is final, and report that result.

## Limits

- Raters agreed exactly on only 43% of the CEFR levels, so some "errors" are matters of opinion.
- The sentences are Wikipedia-style and were rated for English learners, not for people with dyslexia.
- The "lower" validation group is small (69), so its scores are less certain.
- Labels are hints. The app should let users ignore or hide them.
