# Voice tutor interaction flow

1. User starts reading aloud mode.
2. ReadMate splits the visible passage into sentences and speaks the current sentence.
3. User interrupts and activates the microphone control (or a supported wake/interrupt mechanism added later).
4. Speech recognition puts the question in the text box; the user checks it and presses Send.
5. Reading pauses before listening starts. The frontend sends the current passage and transcript to `POST /api/assist` with task `voice_question`.
6. The AI answers using the passage as context. If the passage does not contain the answer, it says so rather than inventing details.
7. ReadMate speaks the answer. User may ask another question, request a repeat/slower explanation, or resume reading.
8. Resume from the start of the interrupted sentence.

## Example utterances
- “What does this word mean?”
- “Can you explain that more simply?”
- “Give me an example.”
- “Spell that word.”
- “Read that sentence again.”
- “Speak more slowly.”
- “Continue reading.”

## Implementation notes
The supplied starter uses browser Web Speech APIs where available. It is a scaffold, not a full conversational agent: reliable interruption detection, precise resume position, continuous hands-free listening and word-level highlighting require additional work and browser testing. Always provide visible controls and typed fallback.
