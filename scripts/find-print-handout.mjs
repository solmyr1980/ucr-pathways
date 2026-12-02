import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const index = JSON.parse(readFileSync(new URL('../publication/print-handouts/interest-index.json', import.meta.url), 'utf8'));
const { wording, specificWording, plans } = index;
const filler = new Set("i m am im id me my really mainly mostly particularly also interested interests interest in into study studying studies learn learning about combine combining or and with plus of the a an at ucr both how can could want to would like love enjoy do does is there it please programme program that but for much".split(" "));

function words(value) {
  return value.toLowerCase().normalize('NFKD').replace(/\p{M}/gu, '')
    .replace(/[’']/g, '').match(/[\p{L}\p{N}]+/gu) ?? [];
}

function phraseIndex(entries) {
  const values = new Map();
  let longest = 0;
  for (const [phrase, value] of entries) {
    const tokens = words(phrase);
    const key = tokens.join(' ');
    if (values.has(key) && values.get(key) !== value) {
      throw new Error(`Ambiguous interest phrase: ${phrase}`);
    }
    values.set(key, value);
    longest = Math.max(longest, tokens.length);
  }
  return (tokens, start) => {
    for (let size = Math.min(longest, tokens.length - start); size > 0; size--) {
      const key = tokens.slice(start, start + size).join(' ');
      if (values.has(key)) return { size, key, value: values.get(key) };
    }
    return null;
  };
}

const phrases = entries => phraseIndex(entries.map(text => [text, text]));
const introduction = phrases(wording.introductions);
const ending = phrases(wording.questionEndings);
const technical = phrases([...wording.unmatchedPhrases, ...specificWording.flatMap(rule => rule.exclude || [])]);
const nonlegalComplement = phrases(wording.nonlegalComplements);
const nonlegalModifiers = new Set(wording.nonlegalModifiers.map(value => words(value)[0]));
const connectors = new Set(['and', 'or', 'plus', 'with', 'but']);
const questionWords = new Set(['how', 'why', 'what', 'whether', 'do', 'does']);
const focusedPhrases = new Map();

const vocabulary = [];
for (const [topic, aliases] of Object.entries(index.topics)) {
  for (const phrase of [topic, ...aliases, ...(wording.aliases[topic] || [])]) {
    vocabulary.push([phrase, topic]);
  }
}
vocabulary.push(['stats', 'Statistics']);
for (const rule of specificWording) {
  for (const phrase of rule.terms) {
    vocabulary.push([phrase, rule.topic]);
    focusedPhrases.set(words(phrase).join(' '), rule);
  }
}
const existingPhrases = phraseIndex(vocabulary);
const fields = [...new Set(plans.flatMap(plan => Object.keys(plan.fields)))];
const fieldsByTopic = new Map();
const extraFields = [];
for (const field of fields) {
  const tokens = words(field);
  const phrase = existingPhrases(tokens, 0);
  const exact = phrase?.size === tokens.length;
  fieldsByTopic.set(exact ? phrase.value : field, field);
  if (!exact) extraFields.push(field);
}
const interest = phraseIndex([...vocabulary, ...extraFields.map(field => [field, field])]);
const fieldTopics = new Set(extraFields);
const knownTopics = new Set([...Object.keys(index.topics), ...fieldTopics]);

function parseInterests(query) {
  const requested = new Set();
  const focus = new Map();
  // Keep the supported and unsupported kinds of differential equations separate.
  query = query.replace(/\bordinary and (partial|stochastic) differential equations\b/gi,
    'ordinary differential equations and $1 differential equations')
    .replace(/\b(?:comparing )?numerical methods for (?:solving (?:an? )?)?(?=(?:ordinary )?differential equations?\b)/gi,
      'numerical methods and ')
    .replace(/\busing numerical methods to solve (?:a|an) /gi, 'numerical methods and ')
    .replace(/\binvestigating how (.+?) changes soil quality\b/gi, '$1 and soil quality');
  for (const part of query.split(/[,;&+/|]/u)) {
    const tokens = words(part);
    let unknown = [];
    let clauseStart = true;
    let question = false;
    let followsTopic = false;
    function flush() {
      if (unknown.length) requested.add(unknown.join(' '));
      unknown = [];
    }
    for (let i = 0; i < tokens.length;) {
      const token = tokens[i];
      if (clauseStart && questionWords.has(token)) question = true;
      const nonlegalLaw = (token === 'laws' || token === 'law') &&
        (nonlegalModifiers.has(tokens[i - 1]) || (tokens[i + 1] === 'of' && nonlegalComplement(tokens, i + 2)));
      const protectedPhrase = technical(tokens, i);
      const hit = !protectedPhrase && !nonlegalLaw && interest(tokens, i);
      const intro = clauseStart && introduction(tokens, i);
      const tail = question && followsTopic && ending(tokens, i);
      if (hit) {
        flush();
        requested.add(hit.value);
        const rule = focusedPhrases.get(hit.key);
        if (rule) focus.set(hit.value, rule.new ? hit.value : rule.group);
        i += hit.size;
        followsTopic = true;
        clauseStart = false;
      } else if (protectedPhrase || nonlegalLaw) {
        const size = protectedPhrase?.size || 1;
        unknown.push(...tokens.slice(i, i + size));
        i += size;
        clauseStart = followsTopic = false;
      } else if (intro || (tail && (i + tail.size === tokens.length || connectors.has(tokens[i + tail.size])))) {
        flush();
        i += (intro || tail).size;
        if (intro) question = true;
        followsTopic = false;
      } else {
        if (filler.has(token)) flush();
        else unknown.push(token);
        clauseStart = connectors.has(token) || (clauseStart && filler.has(token));
        followsTopic = false;
        i++;
      }
    }
    flush();
  }
  return { requested: [...requested], focus };
}

const lightweight = /\b(math(?:s|ematics)?|statistics|stats)[- ]light\b/gi;
const quantifier = /\b(no|zero|without(?: any)?|little|less|minimal|minimal use of|not (?:too )?much|without too much|as little|(?:(?:largely|mostly) )?avoid(?:s|ing)?|limit(?:ed)?|(?:do not|don['’]t) want(?: any)?)\s+(math(?:s|ematics)?|statistics|stats)(?:\s+(?:or|and)\s+(math(?:s|ematics)?|statistics|stats))?\b/gi;
const requirement = /^(no|zero|without(?: any)?|(?:do not|don['’]t) want(?: any)?)$/i;
const titleTopics = new Map(plans.map(plan => [plan.number, new Set(parseInterests(plan.title).requested)]));

function quantitativeRequest(query, preferences) {
  const mode = { math: preferences.math || null, statistics: preferences.statistics || null };
  function add(subject, setting) {
    const key = subject.toLowerCase().startsWith('math') ? 'math' : 'statistics';
    if (mode[key] !== 'none') mode[key] = setting;
  }
  const text = query.replace(lightweight, (_, subject) => {
    add(subject, 'less');
    return ' ';
  }).replace(quantifier, (_, qualifier, first, second) => {
    const setting = requirement.test(qualifier) ? 'none' : 'less';
    add(first, setting);
    if (second) add(second, setting);
    return ' ';
  });
  return { text, mode };
}

function rank(plan, details, query, mode) {
  const { requested, focus } = query;
  const title = titleTopics.get(plan.number);
  const supported = requested.map(topic => focus.has(topic)
    ? details.specific[topic] || 0
    : details.topics[topic] || (fieldTopics.has(topic) ? plan.fields[topic] || 0 : 0));
  const evidence = supported.filter(Boolean);
  if (!evidence.length) return null;
  const matched = requested.filter((_, i) => supported[i]);
  const missing = requested.filter((_, i) => !supported[i]);
  const limited = requested.filter((topic, i) => {
    const field = fieldsByTopic.get(topic);
    return supported[i] > 0 && supported[i] <= 2 && field &&
      !focus.has(topic) && !title.has(topic) && (plan.fields[field] || 0) <= 1;
  });
  const strong = requested.filter((topic, i) => supported[i] > 0 && (title.has(topic) || supported[i] >= 2)).length;
  const titleHits = matched.filter(topic => title.has(topic)).length;
  const depth = 2 * Math.min(...evidence) + evidence.reduce((sum, count) => sum + count, 0);
  const { math, statistics, dataScience, accountingFinance } = plan.quantitative;
  const quantOrder = mode.math ? [math, statistics, dataScience, accountingFinance]
    : mode.statistics ? [statistics, math, dataScience, accountingFinance] : [];
  return {
    result: {
      number: plan.number,
      title: plan.title,
      ...(plan.subtitle ? { subtitle: plan.subtitle } : {}),
      matched: matched.map(topic => focus.get(topic) || topic),
      missing: missing.map(topic => focus.get(topic) || topic),
      limited,
      ...(quantOrder.length ? { quantitative: plan.quantitative } : {}),
    },
    score: [-matched.length, limited.length, -strong, -titleHits, ...quantOrder, -depth, plan.number],
  };
}

function compare(a, b) {
  for (let i = 0; i < a.score.length; i++) {
    if (a.score[i] !== b.score[i]) return a.score[i] - b.score[i];
  }
  return 0;
}

export function findPrintHandouts(query, preferences = {}) {
  const { text, mode } = quantitativeRequest(query, preferences);
  const interests = parseInterests(text);
  const candidates = [];
  for (const plan of plans) {
    if (mode.math === 'none' && plan.quantitative.math > 0) continue;
    if (mode.statistics === 'none' && plan.quantitative.statistics > 0) continue;
    // Keep each catalogue entry's evidence together when matching combinations.
    const options = plan.matches.map(details => rank(plan, details, interests, mode)).filter(Boolean);
    if (options.length) candidates.push(options.sort(compare)[0]);
  }
  const sorted = candidates.sort(compare).map(candidate => candidate.result);
  const complete = sorted.filter(result => result.missing.length === 0 && result.limited.length === 0);
  return {
    status: complete.length ? 'full' : sorted.length ? 'partial' : 'none',
    results: (complete.length ? complete.slice(0, 3) : sorted.slice(0, 1)),
    unrecognised: interests.requested.filter(topic => !knownTopics.has(topic)),
    preferences: mode,
  };
}

function display({ status, results, unrecognised, preferences }) {
  if (status === 'none') {
    const constraint = Object.values(preferences).includes('none') ? ' within the requested quantitative limits' : '';
    console.log(`No suitable printed match${constraint}.`);
    if (unrecognised.length) console.log(`Interests the index could not match: ${unrecognised.join(', ')}.`);
    return;
  }
  for (const result of results) {
    const { number, title, subtitle, matched, missing, limited, quantitative } = result;
    console.log(`${String(number).padStart(3, '0')}  ${title}${subtitle ? ` (${subtitle})` : ''} — ${matched.join(', ')}`);
    if (missing.length) console.log(`     Partial match. Missing: ${missing.join(', ')}.`);
    if (limited.length) console.log(`     Limited coursework in: ${limited.join(', ')}.`);
    if (quantitative) {
      const { math, statistics, dataScience, accountingFinance } = quantitative;
      console.log(`     Mathematics: ${math} · Statistics/econometrics: ${statistics} · Data science: ${dataScience} · Accounting/finance: ${accountingFinance}`);
    }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2);
  const input = args.filter(arg => !arg.startsWith('--'));
  const flags = new Set(args.filter(arg => arg.startsWith('--')));
  const allowed = new Set(['--json', '--less-math', '--no-math', '--less-statistics', '--no-statistics']);
  if (!input.length || [...flags].some(flag => !allowed.has(flag))) {
    console.error('Usage: node scripts/find-print-handout.mjs "interests" [--less-math|--no-math] [--less-statistics|--no-statistics] [--json]');
    process.exitCode = 2;
  } else {
    const preferences = {
      math: flags.has('--no-math') ? 'none' : flags.has('--less-math') ? 'less' : null,
      statistics: flags.has('--no-statistics') ? 'none' : flags.has('--less-statistics') ? 'less' : null,
    };
    const result = findPrintHandouts(input.join(' '), preferences);
    if (flags.has('--json')) console.log(JSON.stringify(result));
    else display(result);
  }
}
