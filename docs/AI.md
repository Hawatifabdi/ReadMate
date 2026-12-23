# AI help (Hawa)

## Setup
In `.env`: `AI_PROVIDER=gemini`, `AI_API_KEY=your key`, `AI_MODEL=gemini-3.8-flash`.
Use `AI_PROVIDER=mock` to work without a key. Restart the app after editing `.env`.

## Request: POST /api/assist
`{"text": passage, "task": ..., "language": "en" or "sw", "question": ...}`

`question` is the user's question for `voice_question`, and the word for `define`.

## Replies

| Task | Fields |
|---|---|
| simplify, explain, summary, define | task, result, language |
| voice_question | task, result, language, found_in_passage |
| visual_outline | task, result, language, title, steps: [{id, label}] |

Mock replies also have `"mock": true`.

## Errors: {"error": message in the chosen language}

| Status | Meaning |
|---|---|
| 400 | Missing text, question or word, or unknown task |
| 413 | Passage over 20,000 characters or question over 500 |
| 429 | Usage limit reached |
| 501 | No provider or key |
| 502 | Wrong key or model, provider failure, or unusable reply |
| 504 | No answer within 30 seconds |

## Data
The passage and question are sent to Google (Gemini API). ReadMate does not log or save them.
On the free tier, Google may use them to improve its products and people may review them:
do not use private or personal documents. Terms: https://ai.google.dev/gemini-api/terms
