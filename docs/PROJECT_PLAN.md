**READMATE**

Team Guide: what we are building and who does what

*Hawa, Deo, Makena, Mumo and Fardosa • 23 December 2026*

[1. What we are building](#what-we-are-building)

[2. What the starter kit already
does](#what-the-starter-kit-already-does)

[3. Start here (everyone, Week 1)](#start-here-everyone-week-1)

[4. Who does what](#who-does-what)

[Hawa: AI](#hawa-ai)

[Deo: Model and understanding
questions](#deo-model-and-understanding-questions)

[Makena: Screens and reading
experience](#makena-screens-and-reading-experience)

[Mumo: Voice and documents](#mumo-voice-and-documents)

[Fardosa: Definitions, feedback and
testing](#fardosa-definitions-feedback-and-testing)

[5. Working together](#working-together)

# 1. What we are building

ReadMate is a web app that helps people read and understand learning
material in **English or Kiswahili**. A user pastes or uploads a text,
adjusts how it looks, listens to it, asks questions by voice or typing,
and checks their understanding. It is a reading aid. It does **not**
diagnose dyslexia.

| **Feature**         | **What the user gets**                                                       |
|---------------------|------------------------------------------------------------------------------|
| First-visit survey  | Optional questions on spacing, listening and visuals; settings apply at once |
| Reading settings    | Font, size, spacing, background, line length                                 |
| Visual aid          | The text as numbered visual steps, highlighted while it is read              |
| Upload or paste     | Text, TXT or text-based PDF                                                  |
| Read aloud          | Sentence highlighting, pause, resume, repeat, speed                          |
| Ask a question      | By voice or typing; the answer is shown and spoken                           |
| AI help             | Simplify, explain, summarise, step-by-step outline                           |
| Word help           | Spelling (English), pronunciation, simple definition                         |
| Kiswahili           | Screens, voice and AI answers in Kiswahili                                   |
| Check understanding | Optional fill-the-gap questions; no marks saved                              |
| Difficulty hints    | Our own model marks harder sentences (English)                               |

# 2. What the starter kit already does

| **Already working**                                    | **Still to build**                          |
|--------------------------------------------------------|---------------------------------------------|
| First-visit survey with skip, saved settings and reset | Trying the survey questions with real users |
| Visual steps, one card per sentence, without AI        | AI-written key steps and a concept map      |
| Paste and upload; reading view; display settings       | Testing with real documents                 |
| Read aloud, highlighting, pause, repeat                | Testing on real devices and voices          |
| Voice question fills the box for checking, then Send   | Real AI answers                             |
| Language switch and first-draft Kiswahili screens      | Review by a fluent Kiswahili speaker        |
| Fill-the-gap questions in both languages, without AI   | Wider testing and better questions          |
| English spelling suggestions                           | Word definition panel                       |
| Test-mode AI replies marked \[MOCK\] or \[MFANO\]      | Compare view and feedback                   |
| Model training script (15 sample sentences only)       | Real dataset, proper model and evaluation   |

# 3. Start here (everyone, Week 1)

1.  Install Git and Python 3.10 or newer. Unzip the starter kit and open
    the ReadMate folder.

2.  One person puts it in a shared GitHub repository; everyone clones
    it.

3.  Run the setup commands below.

4.  Open http://127.0.0.1:5000, try both languages, then read your own
    section.

5.  Meet once to agree the AI reply formats (Hawa’s section) and confirm
    the deadline.

### Windows (PowerShell)

> python -m venv .venv
>
> .venv\Scripts\Activate.ps1
>
> python -m pip install -r requirements.txt
>
> Copy-Item .env.example .env
>
> python ml/train.py
>
> pytest
>
> python run.py

On macOS or Linux use python3 -m venv .venv, source .venv/bin/activate
and cp .env.example .env; the other commands are the same. If activation
is blocked on Windows, first run Set-ExecutionPolicy -Scope Process
RemoteSigned.

# 4. Who does what

| **Person** | **Main responsibility**                                                 | **Reviews the code of** |
|------------|-------------------------------------------------------------------------|-------------------------|
| Hawa       | AI: answers, simplify, outline, definitions, both languages             | Deo                     |
| Deo        | Difficulty model and understanding questions                            | Fardosa                 |
| Makena     | Screens: settings, outline, compare view, quiz layout, Kiswahili labels | Hawa                    |
| Mumo       | Voice in both languages, reading controls, upload                       | Makena                  |
| Fardosa    | Definition panel, feedback buttons, testing, Kiswahili review           | Mumo                    |

# Hawa: AI

**Your goal:** turn the test replies into real, faithful AI answers in
English and Kiswahili.

**Your files:** app/services/ai_service.py, app/routes.py, tests/

### What to do, in order

| **Step** | **Task**                                                                                                                             | **Week** |
|----------|--------------------------------------------------------------------------------------------------------------------------------------|----------|
| 1        | Choose an AI provider and model with the team. Check cost, limits, data terms and Kiswahili quality with 5 sample passages.          | 1        |
| 2        | Agree the reply formats below with Makena and Mumo. Add the provider library to requirements.txt; put your key only in .env.         | 1        |
| 3        | Replace the placeholder in assist_text for simplify, explain and summary. Use build_instructions(language). Keep mock mode working.  | 2–3      |
| 4        | Add voice_question: answer only from the passage; set found_in_passage to false when it does not contain the answer.                 | 3–4      |
| 5        | Add visual_outline returning title and steps. Add a define task for word meanings (also add it to TASKS in routes.py).               | 4        |
| 6        | Handle missing key, 30-second timeout, usage limit and badly formed replies with a clear message. Write tests using a fake provider. | 4–5      |
| 7        | Run the quality check: 10 passages per language. Any changed number, name, warning or “not” is a fail.                               | 6        |

### What you need from others and give to them

- **Give** Mumo and Makena the agreed formats in Week 1 and working
  answers by Week 4.

- **Give** Fardosa the define task by Week 4.

- **Need** a fluent Kiswahili speaker (arranged by Fardosa) to judge
  Kiswahili answers.

### You are finished when

- All tasks work with the real provider and in mock mode.

- Answers follow the chosen language.

- No key is in GitHub and no passage is written to logs.

### Reply formats to agree

> {"task": "simplify", "result": "text", "language": "en"}
>
> {"task": "voice_question", "result": "text", "found_in_passage": true}
>
> {"task": "visual_outline", "result": "text version", "title": "...",
>
> "steps": \[{"id": 1, "label": "..."}, {"id": 2, "label": "..."}\]}

# Deo: Model and understanding questions

**Your goal:** build a tested sentence-difficulty model and make sure
the practice questions are sensible.

**Your files:** ml/train.py, app/services/ml_service.py,
app/services/quiz_service.py, tests/

### What to do, in order

| **Step** | **Task**                                                                                                                                                                              | **Week** |
|----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------|
| 1        | Choose data. Option: openly licensed parts of CEFR-SP; merge its levels into lower, moderate and higher. Check the licence before using it, and do not commit data you may not share. | 1        |
| 2        | Clean the data and remove duplicates. Split into training, validation and test sets by source document.                                                                               | 2        |
| 3        | Train two simple baselines (most common class; sentence and word length) and TF-IDF with logistic regression.                                                                         | 3        |
| 4        | Test the quiz on 10 English and 10 Kiswahili passages. Record unclear or too-easy questions.                                                                                          | 3        |
| 5        | Improve quiz_service.py: better gap words, fairer wrong choices, more Kiswahili common words in the excluded list.                                                                    | 4        |
| 6        | Choose the best model on validation data; use the test set once. Report macro-F1, precision, recall, confusion matrix and 10 errors.                                                  | 4–6      |
| 7        | Write one page: data source, licence, method, results and limits. State that it is English only and not a dyslexia detector.                                                          | 6        |

### What you need from others and give to them

- **Give** Makena the model labels by Week 4 (the response format
  already exists).

- **Need** Fardosa to report poor quiz questions from testing.

- **Need** a Kiswahili speaker to check quiz questions.

### You are finished when

- The model beats both baselines, or the report honestly says it does
  not.

- python ml/train.py rebuilds the model and pytest passes.

- Every quiz answer comes from the passage.

# Makena: Screens and reading experience

**Your goal:** make the app comfortable and clear to use on a laptop and
a phone, in both languages.

**Your files:** app/static/index.html, styles.css, i18n.js, and
preferences.js, visuals.js

### What to do, in order

| **Step** | **Task**                                                                                                                                                        | **Week** |
|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|----------|
| 1        | Try the survey (preferences.js) with each teammate. Improve the wording and check the settings it chooses feel comfortable.                                     | 2        |
| 2        | Improve the visual steps (visuals.js): short headings, key-word highlighting and icons that match the text.                                                     | 2–3      |
| 3        | Show simplified text beside the original, clearly labelled as AI-generated.                                                                                     | 3        |
| 4        | When Hawa’s AI steps are ready, pass them to renderSteps(). Keep the sentence version for when AI is unavailable. Add a simple concept map only if time allows. | 4        |
| 5        | Show difficulty hints using words or patterns as well as colour.                                                                                                | 4        |
| 6        | Tidy the quiz layout. Add every new label to both en and sw in i18n.js.                                                                                         | 4–5      |
| 7        | Add the privacy notice and check phone layout, keyboard use and 200% zoom.                                                                                      | 5–6      |

### What you need from others and give to them

- **Need** Hawa’s outline format in Week 1 and Deo’s labels by Week 4.

- **Give** Fardosa a place on screen for definitions and feedback by
  Week 3.

- **Agree** with Mumo before changing app.js, because you both affect
  it.

### You are finished when

- Every control works by keyboard and has a label.

- No screen text is missing in either language.

- The page works on a narrow phone screen without sideways scrolling.

### Privacy notice to show

“When you use AI help, your text and question are sent to \[provider
name\]. Voice input may send audio to your browser’s speech service.
ReadMate does not save your text or audio.”

# Mumo: Voice and documents

**Your goal:** make listening and asking by voice reliable in both
languages.

**Your files:** app/static/app.js, app/services/document_service.py,
tests/

### What to do, in order

| **Step** | **Task**                                                                                                                                                      | **Week** |
|----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|----------|
| 1        | Test read aloud and voice input in English and Kiswahili on each team laptop and phone. Record which browser and voice work.                                  | 1        |
| 2        | Choose the demo browser and device. A device without a Kiswahili voice shows a message instead of reading.                                                    | 2        |
| 3        | Test pause, resume and repeat. Pause restarts the current sentence; check this feels right.                                                                   | 2–3      |
| 4        | Show listening state clearly. Handle microphone denied, no speech and network errors, always leaving the typing box available.                                | 3        |
| 5        | After a spoken answer, make it obvious how to resume from the same sentence. Add voice commands “repeat”, “slower”, “continue” and the Kiswahili equivalents. | 4        |
| 6        | Test uploads: normal, scanned, damaged, locked and over 10 MB files.                                                                                          | 5        |
| 7        | Write a short support table of browsers and devices for the report.                                                                                           | 6        |

### What you need from others and give to them

- **Need** Hawa’s voice_question replies by Week 4; use mock mode until
  then.

- **Need** a Kiswahili speaker to check the spoken commands.

- **Give** Fardosa the support table for testing.

### You are finished when

- Listen, ask, hear the answer and resume works on the demo device.

- The passage never changes because of speech or answers.

- Every voice feature has a typing or reading fallback.

# Fardosa: Definitions, feedback and testing

**Your goal:** add two small features, prove the app works, and get the
Kiswahili checked.

**Your files:** new app/static/feedback.js and definitions.js, tests/,
docs/

### What to do, in order

| **Step** | **Task**                                                                                                                                   | **Week** |
|----------|--------------------------------------------------------------------------------------------------------------------------------------------|----------|
| 1        | Find a fluent Kiswahili speaker (a teammate or volunteer). Make a task board and a test sheet.                                             | 1        |
| 2        | Get the Kiswahili screen text in i18n.js and messages in app/messages.py reviewed, and apply the corrections.                              | 2–3      |
| 3        | Build the definition panel: user enters a word, the app calls the define task and labels the answer AI-generated. Start with a fake reply. | 3–4      |
| 4        | Build “Helpful / Not helpful” buttons under AI answers. Keep choices in the browser only.                                                  | 4        |
| 5        | Test the joined-up app using the checklist below. Raise a GitHub issue for each problem and name an owner.                                 | 5–6      |
| 6        | With consent, ask 3–5 adults to try it. Do not ask about diagnoses or record names.                                                        | 7        |
| 7        | Collect screenshots, results and limitations for the report; organise the demo and record a backup video.                                  | 7–8      |

### What you need from others and give to them

- **Need** Hawa’s define task and Makena’s screen space.

- **Need** everyone to fix their issues by Week 7.

- **Give** Deo examples of poor quiz questions.

### You are finished when

- Both small features work in both languages.

- Every checklist item has a result.

- No serious problem is still open.

### Testing checklist

| **Check**                                   | **English** | **Kiswahili** |
|---------------------------------------------|-------------|---------------|
| Survey: answer, skip, reload, reset         |             |               |
| Visual steps follow the text being read     |             |               |
| Upload a document; change settings; reload  |             |               |
| Read, pause, resume, repeat, stop           |             |               |
| Ask by voice, then by typing                |             |               |
| Deny the microphone: typing still works     |             |               |
| AI replies keep names, numbers and warnings |             |               |
| Quiz questions make sense                   |             |               |
| Word help and pronunciation                 |             |               |
| Keyboard only, phone screen, 200% zoom      |             |               |

# 5. Working together

## Timeline

Proposed dates. Change them to fit the real deadline.

| **Week** | **2027**  | **By the end of the week**                                     |
|----------|-----------|----------------------------------------------------------------|
| 1        | 4–10 Jan  | Everyone set up; AI formats, provider, data and devices chosen |
| 2–3      | 11–24 Jan | Each person’s first features work on their own                 |
| 4        | 25–31 Jan | Features ready to join                                         |
| 5        | 1–7 Feb   | Everything works together                                      |
| 6        | 8–14 Feb  | Testing, model results, fixes                                  |
| 7        | 15–21 Feb | User trials; no new features after this week                   |
| 8        | 22–28 Feb | Report, rehearsal and submission                               |

## Saving your work on GitHub

> git switch main
>
> git pull
>
> git switch -c feature/your-task
>
> \# work, then run: pytest
>
> git add \<files you changed\>
>
> git commit -m "Say what you changed"
>
> git push -u origin feature/your-task

- Open a pull request saying what changed and how to test it. Your
  reviewer must approve before merging.

- Merge small pieces at least once a week.

- Never upload .env, API keys, private documents or data you are not
  allowed to share.

## Team meetings

Meet twice a week for 30 minutes. Each person says what is done, what is
next and what is blocking them. If we fall behind, drop voice commands,
feedback buttons and definitions first. Do not drop testing or Kiswahili
review.

## Demo (about 6 minutes)

| **Show**                                               | **Who** |
|--------------------------------------------------------|---------|
| What ReadMate is and switching to Kiswahili            | Fardosa |
| First-visit survey, upload, word help and visual steps | Makena  |
| Read aloud, ask by voice, resume                       | Mumo    |
| Simplify, outline and answers                          | Hawa    |
| Check understanding, difficulty hints and limits       | Deo     |
