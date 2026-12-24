const $ = id => document.getElementById(id);
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const SPEECH_LANG = { en: 'en-US', sw: 'sw-KE' };
let recognition = null, session = 0, passage = '', spans = [], current = 0;

const lang = () => $('language').value;
const t = (key, values = {}) => (STRINGS[lang()][key] || key).replace(/\{(\w+)\}/g, (_, name) => values[name]);
const status = message => { $('status').textContent = message; };
const source = () => $('sourceText').value.trim();

function applyLanguage() {
  stopSpeech(false);
  document.documentElement.lang = lang();
  document.querySelectorAll('[data-i18n]').forEach(el => {
    if (el.id === 'readingView' && passage) return;
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => { el.placeholder = t(el.dataset.i18nPlaceholder); });
  document.querySelectorAll('[data-i18n-label]').forEach(el => el.setAttribute('aria-label', t(el.dataset.i18nLabel)));
  ['status', 'aiOutput', 'analysisOutput', 'spellingOutput', 'quizOutput', 'visualOutput', 'heardQuestion'].forEach(id => { $(id).textContent = ''; });
}

function applySettings() {
  const v = $('readingView'), background = $('background').value;
  Object.assign(v.style, {
    fontFamily: $('fontChoice').value, fontSize: $('fontSize').value + 'px', lineHeight: $('lineSpace').value,
    letterSpacing: $('letterSpace').value + 'em', maxWidth: $('readWidth').value + 'ch', background, color: background === '#222222' ? '#fff' : '#222'
  });
}

// Split after . ! ? only when a space follows, so "3.5" stays whole.
const splitSentences = text => text.split(/(?<=[.!?])(?<!\b(?:Dr|Mr|Mrs|Ms|Prof|Bw|Bi|Jan|Feb|Mar|Apr|Aug|Sep|Sept|Oct|Nov|Dec)\.)(?=\s)/);

function openReader() {
  if (!source()) return status(t('needText'));
  stopSpeech(false);
  passage = source();
  const view = $('readingView');
  view.textContent = '';
  spans = splitSentences(passage).map(sentence => {
    const span = document.createElement('span');
    span.textContent = sentence;
    view.appendChild(span);
    return span;
  });
  current = 0;
  $('aiOutput').textContent = $('quizOutput').textContent = $('analysisOutput').textContent = '';
  status(t('opened'));
  document.dispatchEvent(new Event('passage-opened'));
}

// Speaks text without ever changing the passage.
function say(text, onDone) {
  if (!('speechSynthesis' in window)) return status(t('noSpeech'));
  const mine = ++session;
  speechSynthesis.cancel();
  speechSynthesis.resume();
  const utterance = new SpeechSynthesisUtterance(text);
  const voices = speechSynthesis.getVoices ? speechSynthesis.getVoices() : [];
  const voice = voices.find(v => v.lang.toLowerCase().startsWith(lang()));
  if (voices.length && !voice) return status(t('noVoice'));
  if (voice) utterance.voice = voice;
  utterance.lang = SPEECH_LANG[lang()];
  utterance.rate = Number($('speechRate').value);
  utterance.onend = () => { if (mine === session && onDone) onDone(); };
  utterance.onerror = () => { if (mine === session) status(t('interrupted')); };
  speechSynthesis.speak(utterance);
}

const clearHighlight = () => spans.forEach(s => s.classList.remove('current-sentence'));

function readFrom(index, onlyOne = false) {
  if (!passage) return status(t('needText'));
  clearHighlight();
  if (index >= spans.length) { current = 0; return status(t('finished')); }
  current = index;
  spans[index].classList.add('current-sentence');
  document.dispatchEvent(new CustomEvent('sentence', { detail: index }));
  status(t('reading', { n: index + 1, total: spans.length }));
  say(spans[index].textContent, onlyOne ? null : () => readFrom(index + 1));
}

function stopSpeech(announce = true) {
  session++;
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  if (announce) status(t('stopped'));
}

function pauseReading() {
  session++;
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  status(t('paused'));
}

async function postJSON(path, payload) {
  const response = await fetch(path, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...payload, language: lang() })
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || t('failed'));
  return data;
}

async function runAI(task, question = '') {
  if (!passage) return status(t('needText'));
  pauseReading();
  status(t('working'));
  try {
    const data = await postJSON('/api/assist', { text: passage, task, question });
    $('aiOutput').textContent = data.result;
    status(t('ready'));
    if (task === 'voice_question') say(data.result);
  } catch (error) {
    status(error.message);
    if (task === 'voice_question') say(error.message);
  }
}

async function analyse() {
  try {
    const data = await postJSON('/api/analyse', { text: passage || source() });
    $('analysisOutput').textContent = [data.notice || data.message, ...data.sentences.map(s => `[${s.label}] ${s.text}`)].join('\n');
  } catch (error) { status(error.message); }
}

function showQuiz(questions) {
  const box = $('quizOutput');
  box.textContent = '';
  questions.forEach(q => {
    const set = document.createElement('fieldset');
    const legend = document.createElement('legend');
    legend.textContent = q.prompt;
    const feedback = document.createElement('p');
    feedback.setAttribute('role', 'status');
    set.appendChild(legend);
    q.options.forEach((option, index) => {
      const button = document.createElement('button');
      button.textContent = option;
      button.setAttribute('aria-pressed', 'false');
      button.onclick = () => {
        set.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
        feedback.textContent = index === q.answer_index ? t('correct') : `${t('tryAgain')} ${q.evidence}`;
      };
      set.appendChild(button);
    });
    set.appendChild(feedback);
    box.appendChild(set);
  });
}

async function startQuiz() {
  if (!passage) return status(t('needText'));
  try { showQuiz((await postJSON('/api/quiz', { text: passage })).questions); }
  catch (error) { $('quizOutput').textContent = error.message; }
}

async function checkWord() {
  try {
    const d = await postJSON('/api/spelling', { word: $('wordInput').value.trim() });
    let result = '';
    if (d.is_correct === true) result = t('spelledOk', { word: d.word });
    else if (d.is_correct === false) result = t('suggestions', { list: d.suggestions.join(', ') || t('none') });
    $('spellingOutput').textContent = `${result} ${d.notice}`.trim();
  } catch (error) { $('spellingOutput').textContent = error.message; }
}

function sayWord() {
  const word = $('wordInput').value.trim();
  if (word) say(word);
}

async function uploadDocument(file) {
  const form = new FormData();
  form.append('file', file);
  form.append('language', lang());
  status(t('working'));
  try {
    const response = await fetch('/api/documents/extract', { method: 'POST', body: form });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || t('failed'));
    $('sourceText').value = data.text;
    openReader();
    status(`${data.filename}: ${data.notice}`);
  } catch (error) { status(error.message); }
}

function startListening() {
  if (!SpeechRecognition) return status(t('noMic'));
  pauseReading();  // pause before listening so the microphone does not hear the app
  if (recognition) recognition.abort();
  recognition = new SpeechRecognition();
  recognition.lang = SPEECH_LANG[lang()];
  recognition.interimResults = false;
  recognition.onresult = event => {
    // Put the transcript in the box so the user can correct it before sending.
    const question = event.results[0][0].transcript;
    $('typedQuestion').value = question;
    $('heardQuestion').textContent = t('youAsked', { q: question });
  };
  recognition.onerror = event => status(t('micError', { e: event.error }));
  recognition.start();
  status(t('listening'));
}

$('openReader').onclick = openReader;
$('analyse').onclick = analyse;
$('readAloud').onclick = () => readFrom(current);
$('resumeReading').onclick = () => readFrom(current);
$('repeatSentence').onclick = () => readFrom(current, true);
$('pauseReading').onclick = pauseReading;
$('stopReading').onclick = () => { stopSpeech(); current = 0; clearHighlight(); };
$('checkWord').onclick = checkWord;
$('sayWord').onclick = sayWord;
$('startQuiz').onclick = startQuiz;
$('startListening').onclick = startListening;
$('stopListening').onclick = () => { if (recognition) recognition.stop(); };
$('sendQuestion').onclick = () => { const q = $('typedQuestion').value.trim(); if (q) runAI('voice_question', q); };
$('documentFile').onchange = event => { if (event.target.files[0]) uploadDocument(event.target.files[0]); };
$('simplify').onclick = () => runAI('simplify');
$('explain').onclick = () => runAI('explain');
$('summary').onclick = () => runAI('summary');
$('language').onchange = applyLanguage;
['fontChoice', 'fontSize', 'lineSpace', 'letterSpace', 'readWidth', 'background'].forEach(id => $(id).addEventListener('input', applySettings));
applySettings();
applyLanguage();
