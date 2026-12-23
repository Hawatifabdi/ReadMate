# ReadMate: reading and learning companion (English and Kiswahili)

A student-built reading aid. It does not diagnose dyslexia. Who does what: `docs/PROJECT_PLAN.md`.

## Run it
1. `python -m venv .venv`
2. `source .venv/bin/activate` (Windows: `.venv\Scripts\Activate.ps1`)
3. `python -m pip install -r requirements.txt`
4. `cp .env.example .env` (Windows: `Copy-Item .env.example .env`)
5. `python ml/train.py`
6. `pytest`
7. `python run.py`, then open `http://127.0.0.1:5000`

## What works
- English / Kiswahili switch (Kiswahili wording is a first draft and needs review).
- Optional first-visit survey for spacing, listening and visuals; saved in the browser.
- Visual steps: one numbered card per sentence, highlighted while reading (not an AI summary).
- Paste or upload TXT and text PDF, read aloud with highlighting, pause, resume, repeat.
- Voice or typed questions; AI replies are test replies marked `[MOCK]` / `[MFANO]`.
- Check your understanding: fill-the-gap questions from the passage, no AI needed. Review and limits: `docs/QUIZ_REVIEW.md`.
- English spelling suggestions.
- English sentence-difficulty hints from our own model. Method, results and limits: `docs/MODEL_REPORT.md`.

## Limits
- No real AI provider is connected.
- No Kiswahili spelling check or difficulty model.
- Speech depends on the browser and device voices. Voice input may send audio to the browser's speech service.
- The difficulty model has validation results only; its final test has not been run yet.

## API
All POST endpoints accept `language`: `en` (default) or `sw`.
`/api/health`, `/api/analyse` `{text}`, `/api/assist` `{text, task, question}`, `/api/quiz` `{text}`,
`/api/spelling` `{word}`, `/api/documents/extract` (multipart `file`).
