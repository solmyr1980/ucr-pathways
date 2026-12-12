// Starting selections live only on this page. No browser storage or remote calls.
const diagrams = [
  '<path d="M4 28h24M7 24v-7h4v7m4 0V12h4v12m4 0V7h4v17M4 13l9-8 5 2 7-5"/>',
  '<circle cx="7" cy="8" r="4"/><circle cx="25" cy="8" r="4"/><circle cx="16" cy="25" r="4"/><path d="M11 8h10M9 12l5 9m9-9-5 9M16 8v7"/>',
  '<path d="M6 24Q1 8 27 4q2 25-21 20ZM3 29l17-17M12 20l-1-6m1 6 7 1"/>',
  '<path d="m3 12 13-9 13 9H3ZM7 16v9m6-9v9m6-9v9m6-9v9M3 29h26"/>',
  '<path d="M16 28C-10 11 8-4 16 9c8-13 26 2 0 19ZM3 16h7l3-4 4 9 3-5h8"/>',
  '<path d="M16 9Q10 4 3 6v19q7-2 13 2 6-4 13-2V6q-7-2-13 3v18M7 12l5 1m-5 4 5 1m8-5 5-1m-5 6 5-1"/>',
];

export function chooser({groups,fields}, begin, example) {
  const panel = document.querySelector('#welcome');
  const chosen = panel.querySelector('#chosen');
  const build = panel.querySelector('#build');
  const selected = new Set();
  panel.querySelector('#catalogue').innerHTML = Object.entries(groups).map(([name,keys],i) =>
    `<section class="family"><h2><svg aria-hidden="true" viewBox="0 0 32 32">${diagrams[i]}</svg>${name}</h2>
      ${keys.map(k => `<button data-start="${k}" aria-pressed="false">${fields[k]}<span aria-hidden="true"></span></button>`).join('')}
    </section>`).join('');
  function redraw() {
    build.disabled = !selected.size;
    for (const b of panel.querySelectorAll('[data-start]')) {
      const active = selected.has(b.dataset.start);
      b.disabled = !active && selected.size === 4;
      b.setAttribute('aria-pressed',active);
      b.lastElementChild.textContent = active ? '✓' : '+';
    }
    chosen.innerHTML = `<strong>${selected.size} of 4 selected</strong>` +
      [...selected].map(k => `<button data-clear="${k}" aria-label="Remove ${fields[k]}">${fields[k]}<span aria-hidden="true">×</span></button>`).join('');
    build.firstChild.textContent = selected.size ? 'Build my plan' : 'Choose a subject';
  }
  panel.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    const k = b.dataset.start || b.dataset.clear;
    if (!k) return;
    if (selected.has(k)) selected.delete(k);
    else if (selected.size < 4) selected.add(k);
    redraw();
    if (b.dataset.clear) panel.querySelector(`[data-start="${k}"]`).focus({preventScroll:true});
  });
  build.onclick = () => begin(Object.fromEntries([...selected].map(k => [k,'primary'])));
  panel.querySelector('#demo').onclick = example;
  return (keys = []) => {
    selected.clear();
    keys.forEach(k => selected.add(k));
    redraw();
    panel.hidden = false;
  };
}
