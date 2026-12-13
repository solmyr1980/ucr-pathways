import {setupSpeedTest} from './speed.js';
import {stories} from './stories.js';
import {showDestinations} from './outcomes.js';
import {chooser} from './journey.js';

const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const esc = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const icon = name => `<svg aria-hidden="true"><use href="#${name}"/></svg>`;
const count = (n, item = 'course') => n + ' ' + item + (n === 1 ? '' : 's');
const level = c => +c.at(-3);
const periods = ['Fall 2026', 'Spring 2027', 'Fall 2027', 'Spring 2028', 'Fall 2028', 'Spring 2029'];
const goals = {
  primary: {name: 'Primary', number: 5, level: 3, text: '5 courses, including a 300-level course'},
  secondary: {name: 'Secondary', number: 3, level: 2, text: '3 courses, including a 200- or 300-level course'},
  explore: {name: 'Explore', number: 1, level: 1, text: '1 course at any level'},
};
const initial = () => ({semester: 2, priorities: {PSYC: 'primary'}, mode: 'keep'});
const selected = () => Object.keys(input.priorities);
const tone = key => key ? 'tone-' + selected().indexOf(key) : '';
const mark = key => key ? `<i class="mark ${tone(key)}" aria-hidden="true"></i>` : '';
const title = c => esc(courses[c].name);
const terms = plan => Object.fromEntries(plan.flatMap((row, i) => row.filter(Boolean).map(c => [c, i + 1])));
const fieldsOf = c => courses[c].direct.filter(k => selected().includes(k));
// Compare the same subjects. Preserve the baseline credit where still applicable.
const originalField = c => fieldsOf(c).includes(input.credit?.[c]) ? input.credit[c]
  : result.allocation[c] ?? fieldsOf(c)[0];
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let input = initial(), worker, courses, original, fields, groups, preparation, home;
let result, current, stats, year = 2, pinned = false, holding = false;
let serial = 0, version = 0, drawing = false;
let showChooser, starts, demoPlan;
const steps = [];
let story, scene, routes, openings, sea;
const starting = () => input.start || !!input.prefix;
const heading = (headline, subtitle='') => {
  $('h1').textContent = headline;
  $('.intro p').textContent = subtitle;
  $('.intro p').hidden = !subtitle;
  document.body.classList.toggle('planning', $('#welcome').hidden);
  $('.skip').href = $('#welcome').hidden ? '#results' : '#welcome';
  $('.skip').textContent = $('#welcome').hidden ? 'Skip to your plan' : 'Skip to choices';
};
const list = keys => new Intl.ListFormat('en-GB').format(keys.map(k => fields[k]));
const requests = new Map();

async function json(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error('Could not load ' + path);
  return response.json();
}

function fail() {
  worker?.terminate();
  $('#welcome').hidden = true;
  $('#workspace').hidden = $('#startup').hidden = $('#reset').disabled = $('#speed').disabled = true;
  $('#failure').hidden = false;
  $('#retry').focus();
}

function start() {
  return new Promise((resolve, reject) => {
    worker = new Worker(new URL('./worker.js', import.meta.url), {type: 'module'});
    worker.onerror = () => {
      for (const request of requests.values()) request.reject();
      requests.clear();
      reject();
      fail();
    };
    worker.onmessage = ({data}) => {
      if (data.ready) return resolve();
      if (!data.id) return reject();
      const request = requests.get(data.id);
      requests.delete(data.id);
      if (data.result?.status === 'optimal') request.resolve(data.result);
      else request.reject(new Error(data.error));
    };
  });
}
function solve(state) {
  return new Promise((resolve, reject) => {
    const id = ++serial;
    requests.set(id, {resolve, reject});
    worker.postMessage({id, input: state});
  });
}

// Adopting a plan must not silently reshuffle a tied allocation. Keep the
// verified result until a preference changes, including while moving the slider.
function calculate() {
  const {priorities, adopted, mode} = input;
  if (!input.changeFocus && adopted && mode === 'keep' && selected().length === input.subjects.length &&
      selected().every(k => priorities[k] === adopted[k])) {
    return {plan:input.base, allocation:input.credit, continuation:input.continuation, score:[input.points,0,24,input.gaps,24,0]};
  }
  return solve(input);
}

// Keep only the most recent request while a previous solve is in flight.
async function update() {
  pinned = holding = false;
  controls();
  const panel = $('#results');
  panel.setAttribute('aria-busy', 'true');
  panel.inert = true;
  $('#advance').disabled = $('#back').disabled = $('#reset').disabled = true;
  version++;
  if (drawing) return;
  drawing = true;
  try {
    let v;
    do {
      v = version;
      result = await calculate();
    } while (v !== version);
    original = starting() ? result.plan : input.base || demoPlan;
    home = terms(original);
    current = terms(result.plan);
    stats = selected().map(stat);
    summarize();
    renderPlan();
    $('#startup').hidden = true;
    $('#workspace').hidden = false;
    panel.inert = false;
    panel.setAttribute('aria-busy','false');
    $('#advance').disabled = $('#back').disabled = $('#reset').disabled = false;
    if (input.semester === 5 && !input.final && $('#comparison').hidden) $('#advance').hidden = true;
    $('#announcement').textContent = `${$('#conclusion').textContent}. ${$('#insight').textContent}` +
      (starting() ? '' : ` ${result.score[2]} original courses kept.`);
  } catch (e) {
    console.error(e);
    fail();
  } finally {
    drawing = false;
  }
}

function controls() {
  const {semester, priorities, mode} = input;
  const keys = selected();
  const building = starting();
  const switching = !!input.changeFocus;
  const combined = keys.length > 1;
  heading(input.final ? 'Your chosen plan' : input.demo ? 'Original Psychology example'
    : building ? (combined ? 'Combine your interests' : 'Focus on ' + fields[keys[0]])
    : switching ? 'Change of focus' : 'Explore a change');
  $('#story-controls').hidden = $('#story-summary').hidden = true;
  $('#summary').hidden = $('#stage').hidden = false;
  $('.subjects').hidden = !!input.final;
  $('.next-step').hidden = !!input.final;
  $('#direction').hidden = building || !!input.final;
  $('#workspace').classList.remove('story', 'sea', 'discovery', 'guided');
  $('#workspace').classList.toggle('prefixed', !!input.prefix);
  const lower = input.from || 1;
  $('#workspace').classList.toggle('building',building);
  $('.timing').hidden = building || !!input.final;
  $('.strategy').hidden = !!input.final || (!input.demo && ((building || switching) && !combined));
  $('#stage-name').textContent = input.final ? 'Plan adopted' : input.prefix ? 'After exploring'
    : building ? 'Starting plan' : switching ? 'New direction' : 'Decision point';
  $('#stage-note').textContent = input.final ? 'All your choices are in place.'
    : input.prefix ? `Your first ${count(semester,'semester')} ${semester===1 ? 'stays':'stay'} fixed. Adjust your subjects for the remaining places.`
    : building ? 'Adjust your subjects and priorities. All six semesters are open.'
    : `Starting with ${list(input.subjects)}. ` + (switching
      ? 'The new focus takes priority over keeping your original courses.'
      : 'Choose when your interests change.');
  $('#back').textContent = steps.length ? 'Undo this step' : input.prefix ? 'Back to exploration' : building ? 'Choose starting subjects' : 'Choose another start';
  $('#advance').hidden = !!input.final;
  $('#advance').textContent = building ? 'Explore a change →' : semester === 5 ? 'Adopt this plan' : 'Continue with this plan →';
  $('#advance-note').textContent = input.final ? '' : building ? 'Keep this plan for comparison. Add an interest or switch to a new focus.'
    : semester < 5 ? 'Adopt this plan and move forward one semester.'
    : 'This is your last opportunity to change the plan.';
  $('#semester').min = lower;
  $('#semester').disabled = lower === 5;
  $('#semester').value = semester;
  $('#semester').setAttribute('aria-valuetext', count(semester, 'semester') + ' completed');
  $('.slider').style.setProperty('--progress', (semester - lower) * 100 / Math.max(1,5-lower) + '%');
  all('.ticks span').forEach((el,i) => {
    el.hidden = i+1 < lower;
    el.classList.toggle('chosen', i + 1 === semester);
  });
  $('#fixed').textContent = `${semester * 4} courses fixed · ${24 - semester * 4} still open`;
  if ($('#choices').dataset.keys !== keys.join()) {
    $('#choices').dataset.keys = keys.join();
    $('#choices').innerHTML = keys.map(k => `
      <div class="choice">
        <div class="line"><strong>${mark(k)}${fields[k]}</strong>
        ${keys.length > 1 ? `<button class="remove" data-remove="${k}" aria-label="Remove ${fields[k]}">${icon('x')}</button>` : '<button id="swap" class="hint">Replace</button>'}</div>
        <div class="segmented" role="group" aria-label="${fields[k]} priority">
          ${Object.entries(goals).map(([p,g]) => `<button data-field="${k}" data-priority="${p}" title="${g.text}">${g.name}</button>`).join('')}
        </div>
      </div>`).join('');
  }
  for (const b of all('[data-priority]')) b.setAttribute('aria-pressed', priorities[b.dataset.field] === b.dataset.priority);
  for (const b of all('[data-mode]')) b.setAttribute('aria-pressed', b.dataset.mode === mode);
  $('#add').hidden = keys.length >= 4;
  if ($('#swap')) $('#swap').hidden = !building && !input.demo;
  $('#example').hidden = building || (input.base && !input.demo) || keys.length !== 1 || keys[0] !== 'PSYC';
  const rebuilding = building || switching;
  $('[data-mode=keep]').textContent = rebuilding ? 'Balance' : 'Keep courses';
  $('#strategy-note').textContent = mode === 'keep'
    ? rebuilding ? 'Balance your interests with preparation and complementary subjects.' : 'Keep as much of the original plan as your priorities allow.'
    : Object.values(priorities).includes('primary')
      ? 'Fit in more primary courses while protecting your combined priority score.'
      : 'Choose at least one primary subject for this setting to make a difference.';
}

// Every suggested encounter comes from the fixed slots, including after undo.
function pick(action='add') {
  const change = action === 'focus', exploring = action === 'other';
  const chosen = exploring ? story.keys : selected();
  const done = exploring ? scene.plan.flat().filter(Boolean)
    : starting() && !input.prefix ? [] : original.slice(0, input.semester).flat();
  $('#picker').dataset.action = action;
  $('#picker-heading').textContent = change ? 'Choose a new focus' : action === 'replace' ? 'Replace your subject' : 'Add a subject';
  $('#picker-note').textContent = change ? `Keep the first ${done.length} courses and rebuild the rest around one subject. Compare the plans before deciding.`
    : exploring ? 'You can include a subject you have yet to try.' : 'Keep your current subjects and include another interest. You can change its priority.';
  const evidence = k => {
    const direct = done.filter(c => courses[c].direct.includes(k));
    const related = done.filter(c => !direct.includes(c) && courses[c].support.includes(k));
    return {direct, related};
  };
  const button = k => {
    const active = chosen.includes(k) && (!change || chosen.length === 1);
    const {direct, related} = evidence(k);
    return `<button data-add="${k}" ${active ? 'disabled' : ''}>
      <span>${fields[k]}${change || exploring ? (direct.length ? '<small>Direct · '+courseList(direct)+'</small>' : '') +
        (related.length ? '<small>Related · '+courseList(related)+'</small>' : '') : ''}</span>${icon(active ? 'check' : change ? 'arrow' : 'plus')}</button>`;
  };
  let lists = Object.entries(groups);
  if (change || exploring) {
    const keys = Object.keys(fields);
    lists = [['Subjects you’ve studied',keys.filter(k=>evidence(k).direct.length)],
      ['Related to your courses',keys.filter(k=>!evidence(k).direct.length && evidence(k).related.length)],
      ['Other subjects',keys.filter(k=>!evidence(k).direct.length && !evidence(k).related.length)]];
  }
  $('#subjects-list').innerHTML = lists.filter(([,keys])=>keys.length).map(([name, keys]) =>
    `<section><h3>${esc(name)}</h3>${keys.map(button).join('')}</section>`).join('');
  $('#picker').showModal();
  $('#picker').scrollTop = 0;
}

function stat(k) {
  const goal = goals[input.priorities[k]];
  const codes = result.plan.flat().filter(c => result.allocation[c] === k);
  const baseline = Object.keys(home).filter(c => originalField(c) === k).length;
  const focus = selected().length === 1 && (starting() || input.changeFocus || input.adopted) && !input.demo;
  const target = focus ? starts[k].selected : goal.number;
  const met = focus ? codes.length >= target : codes.length >= goal.number && codes.some(c => level(c) >= goal.level);
  const possible = Object.keys(courses).filter(c => courses[c].direct.includes(k) && earliest(c) <= 6);
  return {k, goal, focus, target, codes, starting:baseline, met, possible, done: codes.filter(c => current[c] <= input.semester).length,
    advanced: codes.filter(c => level(c) === 3).length};
}

// An upper bound, ignoring competition for slots and the other fields.
function earliest(c) {
  if (home[c] <= input.semester) return home[c];
  const {preq, terms} = courses[c];
  const after = preq === 'NONE' ? input.semester : Math.max(input.semester, earliest(preq));
  return terms.find(t => t > after) ?? Infinity;
}
function explanation(s) {
  const {k, possible, goal, codes} = s;
  if (s.focus) {
    const lost = s.target - codes.length;
    const why = input.prefix && openings[input.opening].loss[input.semester-1][k];
    return `${fields[k]} has ${count(codes.length)} here, ${lost} fewer than if you had started there. ` +
      (why || (possible.length < s.target ? 'Some offerings or prerequisites no longer fit.' : 'Fewer places remain after your completed courses.'));
  }
  const pool = Object.values(courses).filter(course => course.direct.includes(k));
  if (input.start && pool.length >= goal.number && codes.length < goal.number) {
    const available = new Set(selected().flatMap(f => starts[f].plan.flat()));
    const limited = [...available].filter(c => courses[c].direct.includes(k));
    if (limited.length < goal.number) return `The starting examples include ${count(limited.length)} in ${fields[k]}. ${k === 'DELT' ? 'The other course is a research project offered only in semester 1.' : ''}`;
  }
  if (!possible.length) return pool.some(course => course.terms.some(t => t > input.semester))
    ? `Every remaining ${fields[k]} course requires earlier study that no longer fits.`
    : `No further ${fields[k]} courses are planned for your remaining semesters.`;
  if (possible.length < goal.number) return pool.length === possible.length
    ? `The catalogue contains only ${count(pool.length)} that count directly towards ${fields[k]}.`
    : `With ${count(6 - input.semester, 'semester')} left, at most ${count(possible.length)} can count towards ${fields[k]} in the whole plan.`;
  if (!possible.some(c => level(c) >= goal.level)) return `No eligible ${goal.level}00-level${goal.level === 2 ? ' or higher' : ''} course fits the timing for ${fields[k]}.`;
  for (const other of stats.filter(o => o.k !== k)) {
    const unique = new Set([...possible, ...other.possible]).size;
    const target = goal.number + other.goal.number;
    if (unique < target && unique < possible.length + other.possible.length)
      return `${fields[k]} and ${fields[other.k]} share courses. At most ${unique} distinct courses can count towards their combined target of ${target}.`;
  }
  if (codes.length >= goal.number) return `${fields[k]} needs a ${goal.level}00-level${goal.level === 2 ? ' or higher' : ''} course to reach its target.`;
  return `${fields[k]} falls ${count(goal.number - codes.length)} short in this mix. Try adjusting the priorities.`;
}

function timingDetails(s) {
  const blocked = Object.keys(courses).filter(c => courses[c].direct.includes(s.k) && earliest(c) > 6);
  if (!blocked.length) return '';
  const past = blocked.filter(c => courses[c].terms.every(t => t <= input.semester));
  const prerequisites = new Map();
  for (const c of blocked.filter(c => !past.includes(c))) {
    const prior = courses[c].preq;
    if (!prerequisites.has(prior)) prerequisites.set(prior, []);
    prerequisites.get(prior).push(c);
  }
  const reasons = [...prerequisites].map(([prior, codes]) => {
    const first = earliest(prior);
    const constraint = first === Infinity ? 'It no longer fits in the plan.'
      : `The earliest you could take it is semester ${first}, too late for the planned offerings.`;
    return `<p><b>${title(prior)}</b> must come before ${codes.map(title).join(', ')}. ${constraint}</p>`;
  }).join('');
  return `<details><summary>Why ${count(blocked.length)} ${blocked.length === 1 ? 'is' : 'are'} out of reach</summary>
    ${reasons}${past.length ? `<p>No later offering is planned for ${past.map(title).join(', ')}.</p>` : ''}</details>`;
}

function switchSummary(k) {
  const added = result.plan.flat().filter(c => !home[c]);
  const direct = added.filter(c => result.allocation[c] === k);
  const related = added.filter(c => !result.allocation[c]);
  const coverage = related.flatMap(c => courses[c].direct);
  const hits = key => coverage.filter(f => f === key).length;
  const subjects = [...new Set(coverage)].sort((a,b) => hits(b) - hits(a)).slice(0,2);
  if (!related.length) return added.length === 1 ? `The new course counts towards ${fields[k]}.`
    : `All ${count(added.length, 'new course')} count towards ${fields[k]}.`;
  return `${count(direct.length,'new course')} in ${fields[k]} and ${related.length} ${related.length === 1 ? 'other' : 'others'}` +
    (subjects.length ? `, including study in ${list(subjects)}.` : '.');
}

function summarize() {
  const met = stats.filter(s => s.met).length;
  const missing = stats.find(s => !s.met);
  const changed = !starting() && result.score[2] < 24;
  const focus = stats[0].focus;
  const n = stats.reduce((sum,s)=>sum+s.codes.length,0);
  const k = stats[0].k;
  $('#conclusion').textContent = focus ? `${count(n)} in ${fields[k]} · ${24-n} other courses`
    : input.demo ? `${met} of ${stats.length} targets met` : `${n} direct courses · ${24-n} other courses`;
  $('#stats').classList.toggle('immediate', focus && !!input.start);
  $('#stats').innerHTML = `<table>
    <thead><tr><th>Subject</th><th class="baseline">Original</th><th>Done</th><th>Direct</th><th>300-level</th><th>${focus ? "If started earlier" : "Target"}</th></tr></thead>
    <tbody>${stats.map(({k, codes, starting, done, advanced, met, goal, target}) => `
      <tr data-stat="${k}" class="${tone(k)}"><th scope="row"><span>${mark(k)}${fields[k]}</span></th>
        <td class="baseline">${starting}</td>
        <td class="done">${done}</td><td><strong class="total">${codes.length}</strong></td>
        <td class="advanced">${advanced}</td>
        <td data-caption="${focus ? 'If started earlier' : 'Target'}"><span class="goal ${met ? 'met' : 'short'}" title="${focus ? "Direct courses in the single-subject starting plan" : goal.text}">
          ${met ? icon('check') : icon('info')}${target}<span class="sr"> courses, ${met ? 'met' : 'unmet'}</span>
        </span></td></tr>`).join('')}
    </tbody></table>`;
  const discovery = starting() && k === 'PSYC' && home.GOSPHIL214 <= 2 && stats.length === 1;
  const csFilm = selected().length === 2 && selected().includes('COMP') && selected().includes('MEDI');
  const limits = focus && starts[k].selected < starts[k].available;
  $('#insight').textContent = missing ? explanation(missing)
    : starting() && result.score[3] < 0 ? `Check the suggested preparation for ${count(-result.score[3])}.`
    : starting() && discovery ? 'In year one, Philosophy of Mind gives you a chance to discover Philosophy.'
    : starting() && csFilm && ['DISGATE102','DISARIN311','MCCLITR111','MCCHEAM111','MCCCOMM312'].every(c=>current[c]) ? 'Mathematics and AI support computing. Literature, art and creative work complement film and media.'
    : starting() && limits ? 'Research in a Sustainable Delta runs only in semester one. ' +
      (input.prefix ? 'You have already completed that semester.' : 'This plan uses that place for Introduction to Data Science.')
    : starting() && focus ? starts[k].question
    : starting() ? 'Each course counts towards one subject at most. Select a course to see what it contributes.'
    : input.final ? 'Your chosen plan includes all five completed semesters.'
    : !changed ? 'Compare changes by adding an interest or choosing a new focus.'
    : input.changeFocus && focus ? switchSummary(k)
    : `${count(24 - result.score[2])} replaced. ${-result.score[3] ? 'Check the suggested preparation for ' + count(-result.score[3]) + '.' : 'Every course counts towards at most one subject.'}`;
  $('#why').textContent = starting() ? 'About this plan' : 'See trade-offs';
}

function details(html) {
  $('#content').innerHTML = html;
  $('#details').showModal();
  $('#details').scrollTop = 0;
}
const prioritiesText = () => `<h2 id="detail-title">How priorities work</h2>
  <p>Set a target for each subject. You can give several subjects the same priority.</p>
  ${Object.values(goals).map(g => `<h3>${g.name}</h3><p>${g.text}.</p>`).join('')}
  <p>A single focus starts with as many direct courses as the recommended plan allows. Priorities matter when several subjects compete for places.</p>
  <p>These are suggested targets for this experiment. UCR does not require these subject counts.</p>
  <p>The planner rewards a first course in each subject before adding depth. It balances all your targets, including study you have already completed. You may get more courses than you asked for.</p>
  <p><b>Balance</b> favours early introductions and preparation. When revising a plan, <b>Keep courses</b> preserves as much of it as possible. <b>Go deeper</b> favours more primary courses. Each setting protects the same combined priority score.</p>`;
const courseList = codes => codes.map(c => title(c)).join(' · ');
const gaps = (c, schedule) => preparation[c] && !preparation[c].some(p => schedule[p] < schedule[c]);
function complement(code) {
  if (code === 'ACCPPDE101') return 'Compulsory first-year course';
  if (result.continuation?.includes(code)) return 'Advanced work in a subject you studied earlier';
  if (selected().includes('MEDI') && selected().includes('COMP')) {
    if (['DISGATE102','DISMATH314','DISARIN311'].includes(code)) return 'Mathematics and AI for computing';
    if (['MCCLITR111','MCCLITR312','MCCHEAM111','MCCHEAM312','MCCCOMM312'].includes(code)) return 'Literature, visual art and creative practice for media';
    if (code === 'GOSSOCI111') return 'Social context for studying media';
  }
  const support = selected().filter(k => courses[code].support.includes(k));
  return support.length ? 'Supporting study for ' + list(support) : 'Other study';
}
function otherStudy() {
  const other = result.plan.flat().filter(c => !result.allocation[c]);
  const groups = new Map();
  for (const c of other) {
    const key = complement(c);
    if (!groups.has(key)) groups.set(key,[]);
    groups.get(key).push(c);
  }
  return `<h3>${count(other.length,'other course')}</h3>` +
    [...groups].map(([key,codes])=>`<p><b>${key}</b> · ${courseList(codes)}</p>`).join('');
}
function tradeoffs() {
  const replaced = Object.keys(home).filter(c => !current[c]);
  const suggestions = result.plan.flat().filter(c => gaps(c, current));
  details(`<h2 id="detail-title">How your subjects fit</h2>
    <p>Direct courses teach a subject in its own right. Each total includes completed courses. A course can count towards only one subject. Supporting courses contribute to your degree without increasing a subject total.</p>
    ${stats.map(s => {
      const shared = result.plan.flat().filter(c => fieldsOf(c).includes(s.k) && result.allocation[c] !== s.k);
      return `<section class="subject-explain"><h3>${mark(s.k)}${fields[s.k]} · ${count(s.codes.length)}</h3>
        <p>${s.focus ? `The catalogue has ${count(starts[s.k].available)} directly related to this subject. A student starting here would take ${s.target}.` +
          (starts[s.k].selected < starts[s.k].feasible ? ' The remaining research project is technically possible but runs only in semester one, before students can build a foundation in methods.' : '')
          : s.goal.name + ' target of ' + s.goal.text + '.'}
          ${starting() ? starts[s.k].question : `Your original plan had ${count(s.starting)} in this subject.`}</p>
        ${s.met ? '' : `<p><b>${explanation(s)}</b></p>`}
        ${s.met ? '' : timingDetails(s)}
        ${s.codes.length ? `<p class="fine">${courseList(s.codes)}</p>` : ''}
        ${shared.map(c => `<p>${title(c)} counts towards ${fields[result.allocation[c]]}.</p>`).join('')}</section>`;
    }).join('')}
    ${result.continuation?.length ? `<p>To fit six advanced courses, this degree also builds on your earlier study through ${courseList(result.continuation)}.</p>` : ''}
    ${otherStudy()}
    ${suggestions.length ? `<h3>Suggested preparation</h3><p>All formal prerequisites are in place. For these courses, check whether you would benefit from earlier study.</p>
      ${suggestions.map(c => `<p><b>${title(c)}</b> could build on ${preparation[c].map(title).join(' or ')}.</p>`).join('')}` : ''}
    ${replaced.length ? `<h3>Courses you would give up</h3><p>${courseList(replaced)}</p>` : ''}
    <h3>How the plan is built</h3><p>${input.start ? 'Each subject has an example curriculum. When you select several subjects, the planner draws on their combined courses.' : `Your first ${count(4 * input.semester)} stay in place. Each experiment compares your choices with the plan you had at this step.`} Each plan includes four courses every semester, Personal &amp; Professional Development in year one and at least six 300-level courses overall.</p>
    <p>The planner balances progress across all subjects. A different set of priorities can change which targets you reach.</p>`);
}
function showCourse(code) {
  const viewOriginal = pinned || holding;
  const schedule = viewOriginal ? home : current;
  const course = courses[code], t = schedule[code], required = course.preq;
  const allocation = viewOriginal ? originalField(code) : result.allocation[code];
  const other = fieldsOf(code).filter(k => k !== allocation);
  const examples = input.start ? selected().filter(k => starts[k].plan.flat().includes(code)) : [];
  const changes = scene ? (t <= scene.locked ? 'Completed' : story.type === 'explore' ? 'Proposed course' : 'Zeeland adaptation')
    : input.start ? 'Starting plan' : t <= input.semester ? 'Completed' : !current[code] ? 'Replaced in your revision'
    : input.prefix ? 'Planned' : !home[code] ? 'Added' : current[code] === home[code] ? 'Unchanged'
    : viewOriginal ? 'Moves to semester ' + current[code] : 'Moved from semester ' + home[code];
  details(`
    <div class="overline">${code} · ${level(code)}00 level · 7.5 EC</div>
    <h2 id="detail-title">${title(code)}</h2>
    <p class="course-term">Semester ${t} · ${periods[t-1]} · ${changes}</p>
    <p>${esc(course.why)}</p>
    ${scene ? `<p><b>${esc(scene.explain(code))}</b></p>` : ''}
    ${!scene && examples.length && !allocation && code !== 'ACCPPDE101' ? `<p>Drawn from the starting curriculum for ${examples.map(k => fields[k]).join(' and ')}.</p>` : ''}
    ${scene ? '' : allocation ? `<p><b>${mark(allocation)}Counts towards ${fields[allocation]} in ${viewOriginal ? 'the original' : 'your'} plan.</b>
      ${other.length ? `It also covers ${other.map(k => fields[k]).join(' and ')}, but each course counts only once.` : ''}</p>`
      : current[code] ? `<p><b>${complement(code)}.</b> This course contributes to your degree without counting towards a subject target.</p>`
      : originalField(code) ? `<p>Counted towards ${fields[originalField(code)]} in the original plan.</p>` : ''}
    <h3>Formal prerequisite</h3>
    <p>${required === 'NONE' ? 'None listed.' : `${title(required)} (${required}) in semester ${schedule[required]}.`}</p>
    ${gaps(code, schedule) ? `<p class="advice">Suggested preparation to discuss with an advisor — ${preparation[code].map(title).join(' or ')}.</p>` : ''}
    <h3>Planned offerings</h3><p>${course.terms.map(t => periods[t-1]).join(' · ')}</p>
    <h3>What you would study</h3><p>${esc(course.description)}</p>`);
}

function card(code, before) {
  if (!code) return '<div class="vacancy" aria-hidden="true"><span>Open</span></div>';
  if (scene) {
    const tag = scene.tags[code];
    const label = tag ? tag.name : code === 'ACCPPDE101' ? 'Compulsory' : 'Supporting study';
    return `<button class="course ${tag ? 'tone-'+tag.i : ''}" data-code="${code}" aria-haspopup="dialog">
      <span class="card-name">${title(code)}</span>
      <span class="course-foot">${tag ? `<span class="key" aria-hidden="true">${tag.i+1}</span><span class="sr">${esc(label)}, </span>${code}` : label}
      ${gaps(code,current) ? '<span class="flags"><span class="sr">Check preparation</span>'+icon('info')+'</span>' : ''}</span></button>`;
  }
  const k = before ? originalField(code) : result.allocation[code];
  const added = !before && !home[code], moved = !before && current[code] !== home[code] && !added;
  const status = added ? 'Added' : moved ? 'Moved' : before && !current[code] ? 'Replaced' : '';
  return `<button class="course ${tone(k)}" data-code="${code}" aria-haspopup="dialog">
    <span class="card-name">${title(code)}</span>
    <span class="course-foot">${mark(k)}${k ? `<span class="sr">${fields[k]}, </span>` : ''}${code}
    <span class="flags">
      ${gaps(code, before ? home : current) ? '<span class="sr">Check preparation</span>' + icon('info') : ''}
      ${status ? `<span class="sr">${status}</span>${icon(added ? 'plus' : moved ? 'move' : 'x')}` : ''}
    </span></span>
  </button>`;
}

function renderPlan() {
  const before = holding || pinned;
  const plan = before ? original : result.plan;
  const kept = result.score[2], moves = kept - result.score[4];
  const retagged = !scene && Object.keys(home).some(c => current[c] && originalField(c) !== result.allocation[c]);
  const changed = !scene && !starting() && (kept !== 24 || moves || retagged);
  if (!drawing) $('#advance').disabled = before;
  $('#comparison').hidden = !changed;
  $('#compare').setAttribute('aria-pressed', pinned);
  $('#hold').disabled = pinned;
  $('#summary').classList.toggle('comparing',before);
  $('#title').textContent = scene ? scene.label : starting() ? 'Your six semesters' : input.final ? 'Adopted plan' : before || !changed ? 'Original plan' : 'Revised plan';
  $('#completed').hidden = !input.semester;
  $('#retention').hidden = !!scene || starting() || !!input.final;
  $('#retention').innerHTML = `<b id="kept">${kept}</b> of 24 kept${moves ? ' · ' + moves + ' moved' : ''}${kept < 24 ? ' · ' + (24-kept) + ' replaced' : ''}${before ? ' in revision' : ''}`;
  $('#added').hidden = kept === 24 || !changed || before;
  $('#moved').hidden = !moves || before;
  $('#replaced').hidden = !before || kept === 24;
  $('#advisory').hidden = !plan.flat().some(c => c && gaps(c, before ? home : current));
  const years = [1,2,3];
  if (!$('#years').childElementCount) {
    $('#years').innerHTML = years.map(y => `<button data-year="${y}">Year ${y}<span class="mini" aria-hidden="true"></span></button>`).join('');
  }
  for (const b of all('[data-year]')) {
    const y = +b.dataset.year;
    b.setAttribute('aria-pressed', y === year);
    b.querySelector('.mini').innerHTML = plan.slice(y*2-2, y*2).flat()
      .map(c => `<i class="${scene ? (scene.tags[c] ? 'tone-'+scene.tags[c].i : !c ? 'empty' : '') : tone(before ? originalField(c) : result.allocation[c])}"></i>`).join('');
  }
  const grid = $('#grid');
  const previous = new Map();
  if (!reduced.matches && !holding) {
    for (const b of all('.course')) {
      if (b.offsetWidth) previous.set(b.dataset.code, {left:b.offsetLeft, top:b.offsetTop, width:b.offsetWidth, height:b.offsetHeight, node:b});
    }
  }
  grid.innerHTML = years.map(y => `
    <section class="year ${y === year ? 'shown' : ''}">
      <h3>Year ${y}</h3>
      ${[2*y-1,2*y].map(t => `<div class="term ${t <= input.semester ? 'locked' : ''}">
        <div class="when"><strong>${t <= input.semester ? icon('lock') + '<span class="sr">Completed </span>' : ''}<span class="sr">Semester </span>${t}</strong><span>${periods[t-1]}</span></div>
        ${plan[t-1].map(c => card(c,before)).join('')}
      </div>`).join('')}
    </section>`).join('');
  if (previous.size) animateChanges(previous);
  showDestinations(plan.flat().every(Boolean) ? plan : null, esc);
}

function animateChanges(previous) {
  for (const b of all('.course')) {
    if (!b.offsetWidth) continue;
    const c = b.dataset.code;
    const old = previous.get(c);
    previous.delete(c);
    if (!old) {
      b.animate([{opacity:0, transform:'translateY(7px)'}, {opacity:1, transform:'none'}],
        {duration:185,delay:75,fill:'backwards',easing:'ease-out'});
    } else {
      const dx = old.left - b.offsetLeft, dy = old.top - b.offsetTop;
      if (dx || dy) b.animate([{transform:`translate(${dx}px,${dy}px)`,zIndex:3},{transform:'none',zIndex:3}],
        {duration:290,easing:'cubic-bezier(.2,.8,.2,1)'});
    }
  }
  if (scene) return;
  for (const old of previous.values()) {
    const ghost = old.node;
    ghost.className = ghost.className.replace('course','leaving');
    ghost.removeAttribute('data-code');
    ghost.setAttribute('aria-hidden','true');
    ghost.inert = true;
    Object.assign(ghost.style, {left:old.left+'px', top:old.top+'px', width:old.width+'px', height:old.height+'px'});
    $('#grid').appendChild(ghost);
    ghost.animate([{opacity:1},{opacity:0}],{duration:110}).onfinish = () => ghost.remove();
  }
}

$('#add').onclick = () => pick();
$('#change-focus').onclick = () => pick('focus');
$('#subjects-list').onclick = e => {
  const k = e.target.closest('[data-add]')?.dataset.add;
  if (!k) return;
  const action = $('#picker').dataset.action;
  $('#picker').close();
  if (action === 'other') {
    if (story.keys.length < 4) story.keys.push(k);
    drawStory(`[data-pick="${k}"]`);
    return;
  }
  if (action === 'focus') {
    input.changeFocus = true;
    input.mode = 'keep';
    input.priorities = {[k]:'primary'};
  } else if (action === 'replace') {
    input.priorities = {[k]:input.priorities[selected()[0]]};
    if (!starting() && !input.demo) input.changeFocus = true;
  } else if (selected().length < 4) input.priorities[k] = starting() ? 'primary' : 'secondary';
  update();
  $(`[data-field="${k}"][aria-pressed=true]`).focus({preventScroll:true});
};
$('#choices').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.id === 'swap') return pick(starting() || input.demo ? 'replace' : 'focus');
  const {remove, field, priority} = b.dataset;
  if (remove) {
    delete input.priorities[remove];
    if (input.adopted && !selected().some(k=>input.subjects.includes(k))) input.changeFocus = true;
  }
  else input.priorities[field] = priority;
  update();
  if (remove) $('#add').focus({preventScroll:true});
};
$('#semester').oninput = e => {
  input.semester = Number(e.target.value);
  year = Math.floor(input.semester/2)+1;
  update();
};
for (const b of all('[data-mode]')) b.onclick = () => {
  input.mode = b.dataset.mode;
  update();
};
$('#example').onclick = () => {
  input = {...initial(),base:demoPlan,subjects:['PSYC'],demo:true};
  Object.assign(input.priorities, {ECON:'primary', ARIN:'secondary'});
  year = 2;
  update();
  $('[data-field="ECON"][aria-pressed=true]').focus({preventScroll:true});
};
function welcome(keys=[]) {
  story = scene = null;
  showDestinations(null,esc);
  $('#story-controls').replaceChildren();
  $('#story-summary').replaceChildren();
  $('#workspace').hidden = true;
  $('#startup').hidden = true;
  $('#grid').replaceChildren();
  $('#announcement').textContent = '';
  steps.length = 0;
  showChooser(keys);
  heading('Degree Lab','Choose what you want to study. See how your three years at UCR could unfold.');
  window.scrollTo(0,0);
}
async function enter(state) {
  scene = story = null;
  input = state;
  year = Math.floor(input.semester/2)+1;
  $('#welcome').hidden = true;
  if ($('#workspace').hidden) {
    $('#startup').textContent = 'Building your plan…';
    $('#startup').hidden = false;
  }
  await update();
  window.scrollTo(0,0);
  $('#controls').focus({preventScroll:true});
}
$('#reset').onclick = () => {
  welcome();
  $('#welcome').focus({preventScroll:true});
};
$('#back').onclick = () => {
  if (steps.length) enter(steps.pop());
  else if (input.prefix) openStory({type:'explore',index:input.opening,depth:input.semester,keys:selected()});
  else welcome(selected());
};
$('#advance').onclick = () => {
  if (drawing || input.final || holding || pinned) return;
  steps.push(structuredClone(input));
  const from = Math.min(input.semester+1,5);
  enter({base:result.plan, credit:result.allocation, continuation:result.continuation, subjects:selected(), adopted:{...input.priorities},
    points:result.score[0], gaps:result.score[3],
    priorities:{...input.priorities}, mode:'keep', from, final:input.semester === 5, semester:input.start ? 2 : from});
};
$('#guide').onclick = () => details(prioritiesText());
$('#why').onclick = () => tradeoffs();
$('#grid').onclick = e => {
  const code = e.target.closest('.course')?.dataset.code;
  if (code) showCourse(code);
};
$('#years').onclick = e => {
  const b = e.target.closest('[data-year]');
  if (b) {
    year = +b.dataset.year;
    renderPlan();
  }
};
$('#compare').onclick = () => {
  pinned = !pinned;
  renderPlan();
  $('#announcement').textContent = (pinned ? 'Original' : 'Revised') + ' plan shown.';
};
const hold = $('#hold');
function preview(flag) {
  if (drawing || holding === flag || pinned || hold.disabled) return;
  holding = flag;
  renderPlan();
}
hold.onpointerdown = e => {
  if (e.button !== 0) return;
  hold.setPointerCapture(e.pointerId);
  preview(true);
};
hold.oncontextmenu = e => e.preventDefault();
hold.onpointerup = hold.onpointercancel = hold.onlostpointercapture = hold.onblur = () => preview(false);
window.addEventListener('blur', () => preview(false));
for (const event of ['keydown', 'keyup']) hold.addEventListener(event, e => {
  if (e.key === ' ' || e.key === 'Enter') {
    e.preventDefault();
    preview(event === 'keydown');
  }
});
for (const dialog of all('dialog')) dialog.addEventListener('click', e => {
  if (e.target !== dialog) return;
  const {left,right,top,bottom} = dialog.getBoundingClientRect();
  if (e.clientX < left || e.clientX > right || e.clientY < top || e.clientY > bottom) dialog.close();
});
$('#retry').onclick = () => location.reload();
$('#reset').disabled = true;
Promise.all([json('catalog.json'), json('preparation.json'), json('device.json'), json('starts.json'),
  json('explore.json'),json('zeeland.json'),start()])
  .then(([catalog, prep, tests, examples, exploration, question]) => {
    ({courses, original:demoPlan, fields, groups} = catalog);
    starts = examples;
    preparation = prep;
    openings = exploration;
    sea = question;
    routes = stories(catalog, openings, sea, esc, icon);
    showChooser = chooser(catalog, priorities => enter({start:true, semester:0, priorities, mode:'keep'}));
    $('#demo').onclick = () => {
      $('#test-dialog').close();
      welcome();
      enter({...initial(),base:demoPlan,subjects:['PSYC'],demo:true});
    };
    setupSpeedTest(solve, tests);
    $('#reset').disabled = false;
    welcome();
  }).catch(fail);

// Preserve slot coordinates on each reveal. Nulls are empty positions, never
// buttons, completed courses or inputs to destination matching.
function drawStory(focus) {
  scene = routes[story.type](story);
  const isSea = story.type === 'investigate';
  $('#workspace').className = 'story ' + (isSea ? 'sea' + (story.customize ? '' : ' guided') : 'discovery');
  for (const selector of ['#stage','.timing','#direction','.subjects','.strategy','.next-step','#summary']) $(selector).hidden = true;
  $('#story-controls').hidden = $('#story-summary').hidden = false;
  $('#story-controls').innerHTML = scene.panel;
  $('#story-summary').innerHTML = scene.summary;
  heading(scene.heading);
  input = {semester:scene.locked, priorities:{}};
  pinned = holding = false;
  original = scene.plan;
  home = current = terms(isSea ? sea.plans[story.mask].terms : original);
  result = {plan:original,allocation:{},score:[0,0,24,0,24,0]};
  renderPlan();
  $('#results').setAttribute('aria-busy','false');
  $('#results').inert = false;
  $('#announcement').textContent = scene.label + '. ' + $('#story-summary').innerText;
  if (focus) {
    const target = $(focus);
    if (target && !target.disabled) target.focus({preventScroll:true});
    else $('#controls').focus({preventScroll:true});
  }
}
function openStory(next) {
  story = next;
  year = 1;
  $('#welcome').hidden = true;
  $('#workspace').hidden = false;
  $('#grid').replaceChildren();
  drawStory('#controls');
  window.scrollTo(0,0);
}
function applyPerspectives(mask) {
  story.draft = mask;
  story.invalid = !sea.plans[mask].terms;
  if (!story.invalid) story.mask = mask;
  drawStory(story.invalid ? '.adjustment' : '#story-summary');
  if (story.invalid) $('.adjustment').scrollIntoView({block:'nearest'});
}
$('#explore').onclick = () => openStory({type:'explore',index:0,depth:0,keys:[]});
$('#investigate').onclick = () => openStory({type:'investigate',step:0,mask:routes.full,draft:routes.full});
$('#story-summary').onclick = e => {
  const fix = e.target.closest('[data-fix]');
  if (fix) applyPerspectives(+fix.dataset.fix);
};
$('#story-controls').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  const {pick:key,bit,review} = b.dataset;
  if (review !== undefined) {
    const group = sea.groups[+review];
    const codes = scene.plan.flat().filter(c => c && scene.tags[c]?.i === +review);
    return details(`<h2 id="detail-title">${esc(group.label)}</h2>
      <p>${esc(group.why)}</p>` + codes.map(c =>
      `<h3>${title(c)}</h3><p>${esc(scene.explain(c))}</p>`).join(''));
  }
  if (key) {
    if (story.keys.includes(key)) story.keys = story.keys.filter(k=>k!==key);
    else if (story.keys.length < 4) story.keys.push(key);
    return drawStory(`[data-pick="${key}"]`);
  }
  if (bit) {
    story.draft ^= +bit;
    story.invalid = false;
    return drawStory(`[data-bit="${bit}"]`);
  }
  switch (b.id) {
    case 'another':
      story.index = (story.index + 1) % openings.length;
      year = 1;
      return drawStory('#another');
    case 'adopt':
    case 'continue-exploring':
      story.depth++;
      year = 1;
      return drawStory('[data-pick]');
    case 'story-back':
      if (!story.depth) return $('#reset').click();
      story.depth--;
      story.keys = [];
      return drawStory(story.depth ? '#continue-exploring' : '#adopt');
    case 'other': return pick('other');
    case 'pursue':
      return enter({prefix:openings[story.index].plan.slice(0,story.depth), opening:story.index,
        semester:story.depth, mode:'keep', priorities:Object.fromEntries(story.keys.map(k=>[k,'primary']))});
    case 'next-reveal':
      story.step++;
      // On phones show a year containing at least one of the new contributions.
      year = 1 + Math.floor(sea.plans[routes.full].terms.findIndex(row => row.some(c =>
        sea.groups.some(g=>g.key === sea.courses[c].group && g.step === story.step))) / 2);
      return drawStory(story.step === sea.steps.length ? '#replay' : '#next-reveal');
    case 'show-all':
      story.overview = true;
      story.step = sea.steps.length;
      return drawStory('#replay');
    case 'replay':
      year = 1;
      story = {type:'investigate',step:0,mask:routes.full,draft:routes.full};
      return drawStory('#next-reveal');
    case 'customize':
      story.customize = true;
      return drawStory('[data-bit]:enabled');
    case 'generate': return applyPerspectives(story.draft);
    case 'restore': return applyPerspectives(routes.full);
  }
};
