// The two routes that can start with an incomplete grid. No solver call until
// the student pursues subjects. Only validated question variants can be applied.
export function stories({courses, fields}, openings, sea, esc, icon) {
  const title = c => esc(courses[c].name);
  const action = (id, label, style = 'outline', disabled = false) =>
    `<button id="${id}" class="${style}" ${disabled ? 'disabled' : ''}>${label}</button>`;
  const back = label => action('story-back', label, 'hint');
  const groups = sea.groups;
  const full = groups.reduce((mask,g) => mask | g.bit, 0);
  const active = (mask, g) => !g.bit || !!(mask & g.bit);
  const tag = i => `<span aria-hidden="true" class="key tone-${i}">${i+1}</span>`;
  const compact = names => new Intl.ListFormat('en-GB').format(names);
  function explore({index, depth, keys}) {
    const o = openings[index];
    const rows = o.plan.slice(0,depth || 1);
    const introductions = [...new Set(o.fields.slice(0,rows.length).flat().filter(Boolean))];
    const featured = [...new Set([...introductions, ...keys])];
    const choices = featured.map((k,i) => {
      const shown = keys.includes(k);
      const direct = rows.flat().filter(c => courses[c].direct.includes(k));
      const related = rows.flat().filter(c => courses[c].support.includes(k));
      const example = direct.length ? direct.map(title).join(' · ')
        : related.length ? 'Related study · ' + related.map(title).join(' · ') : 'New subject';
      return depth
        ? `<button data-pick="${k}" aria-pressed="${shown}" ${!shown && keys.length >= 4 ? 'disabled' : ''}>
            ${tag(i)}<span>${fields[k]}<small>${example}</small></span>${icon(shown ? 'check':'plus')}</button>`
        : `<div>${tag(i)}<span>${fields[k]}<small class="preview-name">${example}</small></span></div>`;
    }).join('');
    const loss = o.loss[rows.length-1];
    const warnings = Object.keys(loss);
    const timing = warnings.length ? `<details class="timing-tip">
      <summary>What might I miss?</summary>
      ${[...new Set(Object.values(loss))].map(why =>
        `<p><b>${compact(warnings.filter(k => loss[k] === why).map(k => fields[k]))}</b> · ${esc(why)}</p>`).join('')}
      </details>` : '';
    const actionPanel = depth
      ? `<div class="eyebrow">After semester ${depth}</div>
        <h2>What would you like to pursue?</h2>
        <p>Pick up to four subjects. You can also try something new.</p>
        <div class="encounters">${choices}</div>
        ${keys.length < 4 ? action('other', icon('plus') + 'Choose another subject','hint') : ''}
        ${action('pursue','Build the rest of my plan ' + icon('arrow'),'primary',!keys.length)}
        ${depth === 1 ? action('continue-exploring','Explore for one more semester') : ''}
        ${back(depth === 1 ? 'Back to combinations' : 'Back to semester one')}`
      : `<div class="eyebrow">Combination ${index+1} of ${openings.length}</div>
        <h2>${esc(o.title)}</h2>
        <p>Try three subjects alongside the compulsory first-year course. Decide what to pursue after your first semester.</p>
        <div class="encounters">${choices}</div>
        ${action('adopt', 'Start with this semester ' + icon('arrow'), 'primary')}
        ${action('another', 'Show me another combination')}${back('Back to all subjects')}`;
    const plan = Array.from({length:6}, (_, i) => rows[i] || Array(4).fill(null));
    const tags = {};
    for (const c of rows.flat()) {
      const i = introductions.findIndex(k => courses[c].direct.includes(k));
      if (i !== -1) tags[c] = {i, name:fields[introductions[i]]};
    }
    const label = depth ? `${4*depth} courses completed · ${24-4*depth} places open` : 'Your first semester';
    return {
      plan, tags, locked:depth, label, panel:actionPanel, heading:'Explore different subjects',
      summary:`<div><h2>${depth ? 'Where next?' : 'Four courses to start'}</h2>
        <p>${depth ? 'Your completed courses stay in their original places. Later choices can change how far you get in a subject.' : 'The remaining five semesters are open. Select a course to see what you would study.'}</p></div>${timing}`,
      explain(c) {
        if (c === 'ACCPPDE101') return 'All students take this course during year one.';
        const direct = courses[c].direct.map(k => fields[k]);
        const related = courses[c].support.map(k => fields[k]);
        return [direct.length ? 'Direct study in ' + compact(direct) + '.' : 'This is a supporting course.',
          related.length ? 'Related study for ' + compact(related) + '.' : ''].join(' ');
      },
    };
  }

  function investigate({step, customize, mask, draft, invalid, overview}) {
    const complete = customize || step === sea.steps.length;
    const plan = sea.plans[mask].terms, tags = {}, roles = {};
    const counts = groups.map(() => 0);
    for (const c of plan.flat()) {
      const meta = sea.courses[c];
      const i = groups.findIndex(g => g.key === meta.group);
      const g = groups[i];
      if (g && active(mask,g)) {
        tags[c] = {i, name:g.label};
        counts[i]++;
      }
      roles[c] = g && !active(mask,g) ? sea.overlap : meta.role + ' · ' + meta.why;
    }
    const reveal = c => complete || (tags[c] && groups[tags[c].i].step <= step);
    const visible = plan.map(row => row.map(c => reveal(c) ? c : null));
    const shown = visible.flat().filter(Boolean).length;
    const current = groups.filter(g => g.step === step);
    const legend = groups.map((g,i) => {
      if (!customize && g.step > step) return '';
      return `<button class="perspective ${!overview && g.step === step ? 'latest' : ''}" data-review="${i}" aria-haspopup="dialog">
        ${tag(i)}<span>${esc(g.label)}</span><b>${counts[i]}<span class="sr"> course${counts[i] === 1 ? '' : 's'}</span></b></button>`;
    }).join('');
    const next = groups.filter(g => g.step === step+1).map(g=>g.short);
    const guided = `<div class="eyebrow">Guided presentation · ${step} / ${sea.steps.length}</div>
      <h2>${complete ? 'The complete degree' : 'Add a perspective'}</h2>
      ${!complete ? action('next-reveal', 'Add ' + esc(next.join(' + ')) + ' ' + icon('arrow'),'primary') : ''}
      ${!complete ? action('show-all','Show complete degree') : ''}
      ${action('customize','Choose perspectives',complete ? 'primary' : 'outline')}
      ${step ? action('replay',icon('undo')+'Replay','hint') : ''}
      ${step ? '<div class="perspectives">' + legend + '</div>' : '<p>Reveal the degree one step at a time, or choose which perspectives to include.</p>'}
      ${complete ? '<p class="support-note">Plus the compulsory first-year course. Select a perspective to review its contribution.</p>' : ''}`;
    const checkboxes = groups.map((g,i) => {
      const checked = active(draft,g);
      return `<button data-bit="${g.bit}" class="perspective" aria-pressed="${checked}" ${!g.bit ? 'disabled' : ''}>
        ${tag(i)}<span>${esc(g.label)}</span>${icon(!g.bit ? 'lock' : checked ? 'check' : 'plus')}</button>`;
    }).join('');
    const edit = customize ? `<div class="eyebrow">Choose perspectives</div>
      <h2>What matters to you?</h2><p>${esc(sea.foundations)}</p>
      <div class="perspectives">${checkboxes}</div>
      ${action('generate','Build this degree '+icon('arrow'),'primary',draft === mask)}
      ${action('restore','Restore the full example')}
      ${action('replay',icon('undo') + 'Replay presentation','hint')}` : '';
    const feedback = () => {
      const suggestion = sea.plans[draft];
      if (!invalid) return '';
      return `<div class="adjustment" tabindex="-1" role="alert">
        <h3>Bring back one or more subjects</h3><p>${esc(suggestion.reason)}</p>
        ${suggestion.fixes.map(fix => `<button data-fix="${fix}">Add ${groups.filter(g => g.bit & ~draft & fix).map(g => esc(g.label)).join(' + ')}</button>`).join('')}
      </div>`;
    };
    const pending = draft !== mask;
    const last = groups.filter(g => active(mask,g)).map(g => esc(g.short));
    const overlap = plan.flat().some(c => !tags[c] && c !== 'ACCPPDE101');
    const customSummary = customize ? `${feedback()}<div>
      <h2>${pending ? 'Last valid degree' : mask === full ? 'All perspectives' : 'Your chosen perspectives'}</h2>
      <p>${compact(last)}.</p>
      <p>${pending ? 'Your changes are pending. ' : ''}${overlap ? esc(sea.overlap) : 'Select a course to see how it helps answer the question.'}</p></div>` : '';
    const intro = overview ? 'Eight perspectives on rising seas' : step ? current.map(g => esc(g.label)).join(' and ') : 'Eight perspectives, one degree';
    return {
      plan:visible, tags, locked:0, label:complete ? 'Your six semesters' : `${shown} of 24 courses revealed`,
      heading:sea.question, panel:customize ? edit : guided,
      summary:customize ? customSummary : `<div><h2>${intro}</h2>
        <p>${overview ? 'Select a perspective to see its courses, or choose which subjects to keep.' : step ? esc(sea.steps[step-1]) : 'Start with environmental science, then see how other disciplines help answer the question.'}</p></div>`,
      explain:c => roles[c],
    };
  }
  return {explore, investigate, full};
}
