// Optional first-visit survey. It records preferences only; it does not assess the reader.
const KEY = 'readmate.preferences';
const CONTROLS = ['fontChoice', 'fontSize', 'lineSpace', 'letterSpace', 'readWidth', 'background', 'speechRate'];
const DEFAULTS = Object.fromEntries(CONTROLS.map(id => [id, $(id).value]));

const load = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } };
function save() {
  const values = Object.fromEntries(CONTROLS.map(id => [id, $(id).value]));
  try { localStorage.setItem(KEY, JSON.stringify({ values, visual: document.body.dataset.visual, language: lang() })); }
  catch { /* storage blocked: settings last until the page closes */ }
}
function setValues(values) {
  CONTROLS.forEach(id => { if (values[id] !== undefined) $(id).value = values[id]; });
  applySettings();
}

$('surveyForm').onsubmit = event => {
  event.preventDefault();
  const ticked = name => event.target.elements[name].checked;
  setValues({
    ...DEFAULTS,
    fontSize: ticked('bigger') ? '25' : DEFAULTS.fontSize,
    lineSpace: ticked('lines') ? '2' : DEFAULTS.lineSpace,
    letterSpace: ticked('letters') ? '0.12' : DEFAULTS.letterSpace,
    readWidth: ticked('narrow') ? '55' : DEFAULTS.readWidth,
    background: ticked('soft') ? '#f1f5ff' : DEFAULTS.background,
    speechRate: ticked('slow') ? '0.8' : DEFAULTS.speechRate
  });
  document.body.dataset.visual = ticked('visual') ? 'yes' : 'no';
  save();
  $('survey').hidden = true;
  if (passage && ticked('visual')) showVisualSteps();
  status(ticked('voice') ? `${t('saved')} ${t('listenHint')}` : t('saved'));
};
$('skipSurvey').onclick = () => { $('survey').hidden = true; save(); };
$('openSurvey').onclick = () => { $('survey').hidden = false; $('survey').scrollIntoView(); };
$('resetSettings').onclick = () => {
  setValues(DEFAULTS);
  document.body.dataset.visual = 'no';
  $('surveyForm').reset();
  try { localStorage.removeItem(KEY); } catch { /* nothing stored */ }
};
[...CONTROLS, 'language'].forEach(id => $(id).addEventListener('change', save));

const stored = load();
if (stored) {
  $('language').value = stored.language || 'en';
  applyLanguage();
  setValues(stored.values || {});
  document.body.dataset.visual = stored.visual || 'no';
} else {
  $('survey').hidden = false;
}
