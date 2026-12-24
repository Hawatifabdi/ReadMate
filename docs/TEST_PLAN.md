# Test plan

## Functional
- Paste text and open reader; adjust each display preference.
- Import UTF-8 TXT and text-based PDF; handle empty, unsupported and scanned PDFs.
- Check correct/misspelled words, empty input and multiword spelling requests.
- Pronounce a word and verify speech output fallback.
- Start, pause, resume and stop reading; verify sentence progression and highlighting.
- Test microphone permission granted/denied and unsupported speech-recognition browsers.
- Ask a spoken question; verify transcript display, passage context and spoken answer.
- Verify typed fallback and AI provider error states.
- Validate visual outline structure and ML one-prediction-per-sentence output.

## AI quality
- Preserve names, numbers, dates, negations, warnings and uncertainty.
- Do not add unsupported facts.
- Simplified version remains faithful to source.
- Voice Q&A is grounded in the supplied passage and says when the answer is not present.
- Visual outline represents source relationships and sequence correctly.

## Accessibility and privacy
- Keyboard-only navigation, visible focus, labels and screen-reader status messages.
- Zoom, responsive viewport, contrast, text resizing and non-colour cues.
- Microphone state is visible; permission denial has a clear fallback.
- No audio or document content is retained by default.

## ML quality
- Document dataset source/licence/labels and preprocessing.
- Prevent duplicate leakage across splits.
- Report baseline, class distribution, macro-F1, confusion matrix and error analysis.
- Clearly state that the model estimates text complexity, not dyslexia.

## Kiswahili
- Switch language: all screen text changes; passage is not altered.
- Ask and hear answers in Kiswahili; test a device with no Kiswahili voice.
- Spelling and difficulty check explain that Kiswahili is not supported.
- A fluent speaker reviews screen text, messages and AI answers.

## Check your understanding
- English and Kiswahili passages give up to three questions; a very short passage gives a clear message.
- Each answer appears in the passage; wrong answers show the source sentence.
- Nothing is scored or saved.
