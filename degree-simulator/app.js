import { explanation, verdict } from './insights.js';

const $ = s => document.querySelector(s);
const all = s => [...document.querySelectorAll(s)];
const names = { psych: 'Psychology', neuro: 'Neuroscience', soc: 'Sociology', econ: 'Economics',
  ai: 'Artificial intelligence', env: 'Environmental science', film: 'Film and media' };
const dates = ['Fall 2026', 'Spring 2027', 'Fall 2027', 'Spring 2028', 'Fall 2028', 'Spring 2029'];
const icon = name => '<svg aria-hidden="true"><use href="#' + name + '"/></svg>';
const esc = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const mark = role => '<i aria-hidden="true" class="mark ' + role + '"></i>';
const narrow = matchMedia('(max-width: 800px)');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const defaults = {subject: null, semester: 2, pref: 'new', year: 1, pinned: false, holding: false};
let state = {...defaults};
let courses, plans, cases, baseline, current, previous, tipTimer;
const grid = $('#grid');
const details = $('#details');
const preview = () => state.pinned || state.holding;
const displayed = () => plans[preview() ? 0 : current.plan];
const findTerm = (plan, code) => plan.findIndex(row => row.includes(code));
const role = code => courses[code].direct === 'psych' ? 'psych' :
  (courses[code].direct === (state.subject || 'neuro') ? 'other' : 'support');
const count = (n, item) => n + ' ' + item + (n === 1 ? '' : 's');
const prefText = pref => ({psych:'Psychology first', equal:'Equal weight', new:(names[state.subject] || 'New interest') + ' first'})[pref];

function controls() {
  const {subject, semester, pref} = state;
  for (const b of all('[data-interest]')) b.setAttribute('aria-pressed', b.dataset.interest === subject);
  for (const b of all('[data-pref]')) {
    b.setAttribute('aria-pressed', b.dataset.pref === pref);
    b.textContent = prefText(b.dataset.pref);
  }
  $('#semester').value = semester;
  $('#semester').setAttribute('aria-valuetext', count(semester,'semester') + ' completed');
  $('.slider').style.setProperty('--pos', (semester - 1) * 25 + '%');
  all('.ticks span').forEach((tick, i) => tick.classList.toggle('here', i + 1 === semester));
  $('#locked-note').textContent = semester * 4 + ' courses fixed · ' + (24 - semester * 4) + ' open places';
}

function scoreRow(field, key) {
  function cell(prop) {
    const before = baseline[field][prop], now = current[key][prop];
    const was = '<span class="was" id="' + key + '-was-' + prop + '">' + before + '</span>';
    const after = '<strong id="' + key + '-' + prop + '">' + now + '</strong>';
    const title = {n:'Courses', advanced:'Advanced', depth:'Depth'}[prop];
    return '<td data-label="' + title + '">' + (state.subject ? was + '<span class="arrow"> → </span>' : '') + after + '</td>';
  }
  return '<tr><th scope="row"><span>' + mark(key) + names[field] + '</span></th>' +
    cell('n') + cell('advanced') + cell('depth') + '</tr>';
}

function outcome() {
  const {subject, semester, pref} = state;
  const name = names[subject];
  $('#start-econ').hidden = Boolean(subject) || semester !== 2;
  $('#jump').hidden = !$('#start-econ').hidden;
  $('#goal').textContent = !subject ? '' : current.met ? 'Goal met' : 'Different balance';
  $('#goal').classList.toggle('met', Boolean(current.met));
  $('#score-table').innerHTML = '<table aria-label="' + (subject ? 'Original and revised course counts and depth' : 'Starting course counts and depth') + '">' +
    '<thead><tr><th scope="col">Subject</th><th scope="col">Courses</th><th scope="col">Advanced</th><th scope="col">Depth</th></tr></thead><tbody>' +
    scoreRow('psych','psych') + scoreRow(subject || 'neuro','other') + '</tbody></table>';
  $('#reading').textContent = subject ? 'Original → Revised · Direct study only' : 'Original plan · Direct study only';
  $('#verdict').textContent = subject ? verdict(current, name, pref) : semester === 2 ? 'Try Economics after semester 2' : 'Choose a new interest';
  $('#explain').textContent = subject ? explanation(subject, semester, current)
    : 'Your first ' + count(4 * semester, 'course') + ' stay in place. Choose a subject to see which courses can change.';
  const same = $('#same');
  const matches = subject ? ['psych','equal','new'].filter(p =>
    cases[[subject,semester,p].join('-')].plan === current.plan) : [];
  same.hidden = matches.length < 2;
  $('#match').hidden = same.hidden;
  $('#match').textContent = same.hidden ? '' : matches.length === 3 ? 'Same plan for all three choices' :
    'Same plan as “' + prefText(matches.find(p => p !== pref)) + '”';
  if (matches.length === 3) {
    // All three preferences coincide when both individual optima fit together.
    if (!current.plan) {
      same.textContent = 'You keep the original 24 courses. No additional ' + name.toLowerCase() + ' course fits in the final semester.';
    } else {
      same.textContent = 'Every remaining ' + name.toLowerCase() + ' option fits alongside all seven original psychology courses.';
      if (current.psych.n === 9) same.textContent += ' Two courses on leadership bring psychology to nine.';
    }
    if (subject === 'econ' && semester === 4) same.innerHTML += ' <button class="link" id="try-film">Try Film and media to see a trade-off</button>';
  } else if (matches.length === 2) {
    const alternative = ['psych','new','equal'].find(p => !matches.includes(p));
    const alt = cases[[subject,semester,alternative].join('-')];
    same.textContent = 'Choosing “' + prefText(alternative) + '” instead gives you ' + count(alt.psych.n, 'psychology course') +
      ' and ' + alt.other.n + ' in ' + name.toLowerCase() + '.';
  }
  const msg = subject ? name + ' after semester ' + semester + '. ' + prefText(pref) + '. ' + $('#goal').textContent + '. ' + $('#verdict').textContent +
    '. ' + count(current.psych.n, 'psychology course') + ', ' + current.psych.advanced + ' advanced. ' +
    name + ', ' + count(current.other.n, 'course') + ', ' + current.other.advanced + ' advanced. ' +
    current.kept + ' of 24 kept. Fits in six semesters. ' + $('#explain').textContent + (same.hidden ? '' : ' ' + $('#match').textContent + '.')
    : 'Original psychology plan. ' + count(semester, 'semester') + ' completed.';
  $('#announcement').textContent = msg;
}

function toolbar() {
  const showOriginal = !state.subject || preview() || !current.plan;
  $('#plan-heading').textContent = showOriginal ? 'Original plan' : 'Revised plan';
  $('#retention').innerHTML = preview() ? '<span id="kept">' + current.kept + '</span> kept in revision' : state.subject ? '<b id="kept">' + current.kept + '</b> of 24 kept' +
    (current.moved ? ' · ' + current.moved + ' moved' : '') : '24 courses · 180 EC';
  $('#compare').setAttribute('aria-pressed', state.pinned);
  $('#hold').disabled = state.pinned;
  $('.compare-tools').hidden = !current.plan;
  $('#add-key').hidden = showOriginal;
  $('#move-key').hidden = showOriginal || !current.moved;
}

function buildGrid() {
  for (let year = 1; year <= 3; year++) {
    const group = document.createElement('section');
    group.className = 'year';
    group.setAttribute('aria-label','Year ' + year);
    group.innerHTML = '<h3>Year ' + year + '</h3>';
    for (let i = 2 * year - 2; i < 2 * year; i++) {
      const term = document.createElement('div');
      term.className = 'term';
      term.innerHTML = '<h4><span>' + icon('lock') + 'Sem ' + (i+1) + '</span><small>' + dates[i] + '</small></h4>';
      group.append(term);
    }
    grid.append(group);
    const button = document.createElement('button');
    button.dataset.year = year;
    $('#overview').append(button);
  }
}

function overview() {
  all('[data-year]').forEach((b, i) => {
    b.setAttribute('aria-pressed', state.year === i + 1);
    const codes = displayed().slice(i * 2, i * 2 + 2).flat();
    const label = 'Year ' + (i + 1);
    const n = kind => codes.filter(code => role(code) === kind).length;
    b.setAttribute('aria-label', label + ', ' + n('psych') + ' psychology, ' + n('other') + ' ' +
      names[state.subject || 'neuro'] + ', ' + n('support') + ' other courses');
    b.innerHTML = label + '<span>' + codes.map(c => mark(role(c))).join('') + '</span>';
  });
  all('.year').forEach((g, i) => g.hidden = narrow.matches && i + 1 !== state.year);
}

function card(code, t) {
  const course = courses[code];
  const start = findTerm(plans[0], code);
  const added = start === -1, moved = !added && start !== t;
  const kind = role(code);
  const button = document.createElement('button');
  button.className = 'course ' + kind;
  button.dataset.code = code;
  const flags = [course.name, course.direct ? names[course.direct] : code === 'ACCPPDE101' ? 'First-year requirement' : 'Supporting study', code.at(-3) + '00 level',
    'Semester ' + (t+1), t < state.semester ? 'Completed' : added ? 'Added' : moved ? 'Moved from semester ' + (start+1) : 'Planned'];
  button.setAttribute('aria-label', flags.join(', '));
  button.setAttribute('aria-haspopup','dialog');
  button.innerHTML = '<span class="course-title">' + (kind === 'support' ? '' : mark(kind)) + esc(course.name) + '</span>' +
    (added || moved ? '<span aria-hidden="true" class="change">' + (added ? '+' : '<svg viewBox="0 0 24 24"><path d="M2 12h20m-14-6-6 6 6 6m8-12 6 6-6 6"/></svg>') + '</span>' : '');
  return button;
}

// Measure each in-flight position before interrupting a transition. A retained course
// animates from its old position, and identical course slots never move.
function draw(animate = true) {
  const motion = animate && !reduce.matches && previous && !preview() && previous.plan !== current.plan;
  const old = new Map();
  if (motion) for (const b of all('#grid .course')) {
    if (b.offsetWidth) old.set(b.dataset.code, [b, b.getBoundingClientRect()]);
  }
  all('.departing').forEach(el => el.remove());
  grid.getAnimations({subtree:true}).forEach(a => a.cancel());
  hideTip();
  toolbar();
  overview();
  const plan = displayed();
  grid.dataset.plan = preview() ? 0 : current.plan;
  all('.term').forEach((term, t) => {
    term.classList.toggle('locked',t < state.semester);
    term.querySelector('h4').setAttribute('aria-label', 'Semester ' + (t+1) + ', ' + dates[t] + (t < state.semester ? ', completed' : ', planned'));
    term.replaceChildren(term.firstElementChild, ...plan[t].map(code => card(code,t)));
  });
  if (motion) {
    const visible = all('#grid .course').filter(b => b.offsetWidth);
    const rects = visible.map(b => b.getBoundingClientRect());
    for (const [i, b] of visible.entries()) {
      const from = old.get(b.dataset.code)?.[1];
      old.delete(b.dataset.code);
      if (from) {
        const dx = from.left - rects[i].left, dy = from.top - rects[i].top;
        if (Math.abs(dx) + Math.abs(dy) > 1)
          b.animate([{transform:'translate(' + dx + 'px,' + dy + 'px)',zIndex:4},{transform:'none',zIndex:4}],
            {duration:460, easing:'cubic-bezier(.2,.6,.2,1)'});
      } else {
        b.animate([{opacity:0,transform:'translateY(7px)'},{opacity:1,transform:'none'}],
          {duration:315,delay:95+(i%4)*30,fill:'backwards',easing:'ease-out'});
      }
    }
    for (const [b, r] of old.values()) {
      b.classList.add('departing');
      b.inert = true;
      b.setAttribute('aria-hidden','true');
      Object.assign(b.style, {left:r.left+scrollX+'px', top:r.top+scrollY+'px', width:r.width+'px', height:r.height+'px'});
      document.body.append(b);
      b.animate([{opacity:1},{opacity:0}],110).onfinish = () => b.remove();
    }
  }
}

function select(patch, animate = true) {
  previous = current;
  state = {...state, ...patch, pinned:false, holding:false};
  const {subject, semester, pref} = state;
  if (patch.subject || patch.semester) state.year = Math.floor(semester/2)+1;
  if (!subject) state.year = 1;
  current = subject ? cases[[subject,semester,pref].join('-')] :
    {plan:0, psych:baseline.psych, other:baseline.neuro, kept:24, moved:0};
  controls();
  outcome();
  draw(animate);
}

function compare(pinned, holding) {
  if (!current.plan || (state.pinned === pinned && state.holding === holding)) return;
  Object.assign(state, {pinned, holding});
  draw(false);
  $('#announcement').textContent = preview() ? 'Showing the original plan.' : 'Showing your revised plan.';
}

function openDialog(html) {
  hideTip();
  $('#content').innerHTML = html;
  details.showModal();
  details.scrollTop = 0;
}
function how() {
  openDialog(`<h2 id="detail-title">How we count</h2>
    <p>Each of the 24 courses counts once. We count direct study towards one subject, even when it also helps with another. Select a course to see its role.</p>
    <p>Advanced means 300 level. Each subject gets the highest depth it reaches. These labels describe this example only and carry no formal UCR qualification.</p>
    <dl><dt>None</dt><dd>0 direct courses</dd>
    <dt>Explore</dt><dd>At least 1</dd>
    <dt>Develop</dt><dd>At least 3, including a 200-level course</dd>
    <dt>Focus</dt><dd>At least 5, including 1 advanced course</dd>
    <dt>Specialize</dt><dd>At least 7, including 2 advanced courses</dd></dl>
    <p>Focus and Specialize also require a lower-level course in the subject or relevant preparation before at least one advanced course.</p>
    <h3>What does “first” mean?</h3>
    <p>We look for the greatest depth, then the most courses and advanced work in your preferred subject. We then fit in as much of the other subject as possible. For equal weight, we strengthen the weaker subject first.</p>
    <p>A subject leads when it has more courses and reaches at least the same depth. Equal weight means the same positive count and depth. We keep useful courses even if that leaves the balance uneven. Other combinations may be possible.</p>
    <p>Each choice starts from the same fictional plan. We check the planned offerings for this cohort, earlier prerequisites, first-year Personal &amp; Professional Development and at least six advanced courses overall.</p>`);
}
function courseDetails(code) {
  const {name, preq, description, direct, why, overlap, supports} = courses[code];
  const plan = displayed();
  const t = findTerm(plan,code), prev = findTerm(plans[0],code);
  const position = t < state.semester ? 'Completed' : prev < 0 ? 'Added' : prev !== t ? 'Moved from semester ' + (prev+1) : 'Planned';
  const need = preq === 'NONE' ? 'None' : esc(courses[preq].name) + ' (' + preq + '), semester ' + (findTerm(plan,preq)+1);
  const roleText = direct ? 'Counts towards ' + names[direct].toLowerCase() + '.' :
    supports.length ? 'Supports ' + supports.map(s => names[s].toLowerCase()).join(' and ') + ' without adding to subject depth.' : 'Required in year 1.';
  const shared = overlap.length ? ' Also covers ' + overlap.map(s => names[s].toLowerCase()).join(' and ') + '. Its credits count once.' : '';
  const secondary = direct && supports.length ? ' It also supports ' + supports.map(s => names[s].toLowerCase()).join(' and ') + '.' : '';
  return `<p class="eyebrow">${code} · ${code.at(-3)}00 level · 7.5 EC</p>
    <h2 id="detail-title">${esc(name)}</h2>
    <p class="context">${dates[t]} · Semester ${t+1} · ${position}</p>
    <p><b>Prerequisite</b> · ${need}</p>
    <div class="role"><strong>${roleText}</strong>${shared}${secondary} ${esc(why)}</div>
    <h3>What you study</h3><p>${esc(description)}</p>`;
}

function hideTip() {
  clearTimeout(tipTimer);
  $('#tip').hidden = true;
}
function showTip(button) {
  const tip = $('#tip');
  const code = button.dataset.code, c = courses[code];
  const r = button.getBoundingClientRect();
  const need = c.preq === 'NONE' ? 'None' : courses[c.preq].name;
  tip.innerHTML = '<strong>' + code + ' · 7.5 EC</strong><p>' + esc(c.description) + '</p>Prerequisite · ' + esc(need);
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = Math.max(8,Math.min(innerWidth-w-12,r.left + (r.width-w)/2)) + 'px';
  const top = r.top > h + 14 ? r.top-h-10 : r.bottom+10;
  tip.style.top = top + 'px';
  if (top + h > innerHeight - 4) {
    tip.innerHTML = '<strong>' + code + ' · 7.5 EC</strong><p>' + esc(c.why) + '</p>Prerequisite · ' + esc(need);
    const y = r.top > tip.offsetHeight + 14 ? r.top-tip.offsetHeight-10 : r.bottom+10;
    tip.style.top = y + 'px';
    if (y + tip.offsetHeight > innerHeight - 4) tip.hidden = true;
  }
}

function listen() {
  for (const b of all('[data-interest]')) b.onclick = () => select({subject:b.dataset.interest});
  for (const b of all('[data-pref]')) b.onclick = () => select({pref:b.dataset.pref});
  $('#semester').oninput = e => select({semester:e.target.valueAsNumber});
  $('#start-econ').onclick = () => {
    select({subject:'econ'});
    $('[data-interest=econ]').focus();
  };
  $('#reset').onclick = () => select(defaults);
  $('.help').onclick = how;
  $('#same').onclick = e => {
    if (e.target.id === 'try-film') {
      select({subject:'film'});
      $('#results').focus();
    }
  };
  $('#overview').onclick = event => {
    const b = event.target.closest('button');
    if (b) {state.year = Number(b.dataset.year); overview();}
  };
  $('#compare').onclick = () => compare(!state.pinned, false);
  const hold = $('#hold');
  hold.onpointerdown = e => {
    if (e.button !== 0 || !e.isPrimary) return;
    hold.setPointerCapture(e.pointerId);
    compare(false, true);
  };
  const release = () => {if (state.holding) compare(false, false);};
  hold.onpointerup = hold.onpointercancel = hold.onlostpointercapture = hold.onblur = release;
  hold.oncontextmenu = e => e.preventDefault();
  hold.onkeydown = e => {
    if ([' ', 'Enter'].includes(e.key)) {e.preventDefault(); compare(false, true);}
  };
  hold.onkeyup = e => {if ([' ', 'Enter'].includes(e.key)) release();};
  window.addEventListener('blur',release);
  document.addEventListener('visibilitychange',release);
  narrow.addEventListener('change',overview);
  grid.onclick = e => {
    const b = e.target.closest('.course');
    if (b) openDialog(courseDetails(b.dataset.code));
  };
  details.onclick = e => {
    const r = details.getBoundingClientRect();
    if (e.target === details && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) details.close();
  };
  grid.addEventListener('focusin', e => {
    const b = e.target.closest('.course');
    if (!b) return;
    hideTip();
    tipTimer = setTimeout(() => { if (b.matches(':focus-visible') && !details.open) showTip(b); },180);
  });
  grid.addEventListener('focusout',hideTip);
  window.addEventListener('scroll',hideTip,{passive:true});
  window.addEventListener('resize',hideTip);
  document.addEventListener('keydown',e => { if (e.key === 'Escape') hideTip(); });
}

async function start() {
  const response = await fetch('./plans.json');
  if (!response.ok) throw Error('Could not load plans');
  ({courses, plans, cases, baseline} = await response.json());
  buildGrid();
  listen();
  select({},false);
  $('#simulator').hidden = false;
  $('#loading').remove();
}
start().catch(e => {
  $('#loading').textContent = 'The course plans could not load. Please refresh this page.';
  console.error(e);
});
