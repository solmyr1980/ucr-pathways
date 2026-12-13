// Public-only regression tests. No alumni records or record keys are needed.
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {destinations} from '../../degree-lab/destinations.js';

const root = new URL('../../', import.meta.url);
const read = file => readFileSync(new URL(file, root), 'utf8');
const json = file => JSON.parse(read(file));
const approved = json('_study-options-pilot/destinations.json');
const catalog = json('degree-lab/catalog.json');
const pairs = new Set(), names = new Set();
const size = ({programmes, employers}) => [programmes.length, employers.length];
const sum = (a,b) => a.map((n,i) => n + b[i]);
for (const group of Object.values(approved)) {
  for (const pair of group.masters ?? group.postgraduate) pairs.add(JSON.stringify(pair));
  for (const name of group.employers) names.add(name);
}
assert.equal(Object.keys(approved).length, 7);
assert.deepEqual(Object.values(approved).map(g => [(g.masters ?? g.postgraduate).length, g.employers.length])
  .reduce(sum, [0,0]), [114,99]);

// Every data literal in the client must be an approved name, a course, or a
// fixed piece of implementation vocabulary. Validate complete programme pairs.
const source = read('degree-lab/destinations.js');
const allowed = new Set([...Object.keys(catalog.courses), ...names,
  ...[...pairs].flatMap(p => JSON.parse(p)), 'en', ' ', 'GATE', 'string', '\\n',
  'Master’s programmes', 'Postgraduate programmes']);
const clean = source.replace(/\/\/[^\n]*/g, '');
assert.doesNotMatch(clean, /[`"]|fetch\(|localStorage|sessionStorage|document\.|console\.|XMLHttpRequest/);
for (const [,value] of clean.matchAll(/'([^']*)'/g)) {
  if (allowed.has(value)) continue;
  const tokens = value.split(' ');
  assert(tokens.every(c => c in catalog.courses || /^[A-Z]{4}$/.test(c)), 'Unapproved public literal');
}
for (const [,p,i] of clean.matchAll(/\['([^']+)', '([^']+)'\]/g)) {
  if (p in catalog.courses || p.split(' ').every(c => c in catalog.courses)) continue;
  if (names.has(p) && names.has(i)) continue;
  assert(pairs.has(JSON.stringify([p,i])), 'Unapproved programme and institution pairing');
}
assert(!readdirSync(new URL('degree-lab/', root)).some(n => /\.(xlsx?|csv|tsv|db|parquet|zip)$/i.test(n)));

function check(plan) {
  const match = destinations(plan);
  assert.deepEqual(Object.keys(match).sort(), ['employers','heading','programmes']);
  assert.deepEqual(destinations(plan.map(row => [...row].reverse())), match);
  for (const p of match.programmes) assert(pairs.has(JSON.stringify(p)));
  for (const e of match.employers) assert(names.has(e));
  assert.equal(new Set(match.programmes.map(x => JSON.stringify(x))).size, match.programmes.length);
  assert.equal(new Set(match.employers).size, match.employers.length);
  assert.equal(match.heading, match.programmes.some(([p]) => p === 'Juris Doctor')
    ? 'Postgraduate programmes' : 'Master’s programmes');
  return match;
}

// The reviewed selections provide the allow-list. A new course-level screen
// can suppress weak matches and admit an example from a second relevant group.
for (const [slug, group] of Object.entries(approved)) {
  const html = read('study-options-pilot/' + slug + '/index.html');
  const codes = [...html.matchAll(/<p class="code">([A-Z0-9]+)/g)].map(m => m[1]);
  assert.equal(codes.length, 24);
  const plan = Array.from({length:6}, (_, i) => codes.slice(4*i, 4*i+4));
  const result = check(plan);
  assert(result.programmes.some(p => (group.masters ?? group.postgraduate)
    .some(pair => JSON.stringify(pair) === JSON.stringify(p))));
  if (slug === 'economics-business-data') {
    assert.deepEqual(result.programmes, group.masters);
    assert.deepEqual(result.employers, []);
  } else {
    assert(result.employers.some(name => group.employers.includes(name)));
  }
  console.log(slug, ...size(result));
}

const starts = json('degree-lab/starts.json');
const plans = Object.values(starts).map(v => v.plan);
const covered = plans.filter(p => size(check(p)).some(Boolean));
console.log('Focus starts with examples', covered.length, 'of', plans.length);
assert.deepEqual(size(check(starts.ENTR.plan)), [0,0]);
assert.deepEqual(size(check(starts.DATA.plan)), [2,0]);
assert.equal(check(starts.LAWJ.plan).heading, 'Postgraduate programmes');
const medical = check(starts.BIOM.plan);
assert(medical.programmes.some(([p]) => p === 'Drug Innovation'));
assert(medical.employers.includes('Medicines Evaluation Board (CBG-MEB)'));
const missing = starts.BIOM.plan.map(row => row.map(c => c === 'HCBBIOM311' ? 'GOSPOLI313' : c));
const excluded = check(missing);
assert(!excluded.programmes.some(([p]) => p === 'Drug Innovation'));
assert(!excluded.employers.includes('Medicines Evaluation Board (CBG-MEB)'));
for (const plan of [null, [], starts.LAWJ.plan.slice(0,5), Array(6).fill(starts.LAWJ.plan[1]),
                    starts.BIOM.plan.map(row => row.map(c => c === 'HCBBIOM311' ? null : c))]) {
  assert.deepEqual(size(destinations(plan)), [0,0]);
}
const questions = json('degree-lab/zeeland.json').plans;
const valid = questions.filter(q => q.terms);
const supported = valid.filter(q => size(check(q.terms)).some(Boolean));
console.log('Question plans with examples', supported.length, 'of', valid.length);
const example = check(questions[127].terms);
assert(example.programmes.some(([p]) => p === 'Water Science and Management'));
assert(example.employers.includes('Deltares'));
assert(!example.programmes.some(([p]) => p.includes('Aquaculture')));
assert.deepEqual(check(starts.BIOM.plan), medical);
console.log('Public labels, static asset checks, source cases and exclusions passed.');
