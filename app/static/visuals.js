// Visual steps: the passage drawn as a numbered flow, one card per sentence.
// Works without AI. Later, pass AI-written steps to renderSteps() instead.
function renderSteps(labels) {
  const box = $('visualOutput');
  box.textContent = '';
  const heading = document.createElement('h3');
  heading.textContent = t('visualTitle');
  const list = document.createElement('ol');
  list.className = 'flow';
  labels.forEach(label => {
    const item = document.createElement('li');
    item.textContent = label.trim();
    list.appendChild(item);
  });
  box.append(heading, list);
}

function showVisualSteps() {
  if (!passage) return status(t('needText'));
  renderSteps(spans.map(s => s.textContent).filter(s => s.trim()));
}

$('visual').onclick = showVisualSteps;
document.addEventListener('passage-opened', () => {
  $('visualOutput').textContent = '';
  if (document.body.dataset.visual === 'yes') showVisualSteps();
});
document.addEventListener('sentence', event => {
  document.querySelectorAll('.flow li').forEach((li, i) => li.classList.toggle('current-sentence', i === event.detail));
});
