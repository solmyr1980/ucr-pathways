// The solver works with 1-based semester numbers throughout. See pilot/degree-lab/model.md.
const REWARDS = {
  primary: [110, 76, 70, 50, 45],
  secondary: [96, 65, 58],
  explore: [85],
};
const BONUS = {primary: 16, secondary: 12, explore: 0};
const LEVEL = {primary: 3, secondary: 2, explore: 1};
const level = code => Number(code.at(-3));
const terms = [1, 2, 3, 4, 5, 6];
const ensure = (ok, message = 'The schedule did not pass its final checks.') => {
  if (!ok) throw new Error(message);
};

function selection({semester, priorities, mode, start, base}, catalog) {
  const keys = Object.keys(priorities || {}).sort();
  ensure(Number.isInteger(semester) && (start ? semester === 0 && !base : semester >= 1 && semester <= 5) &&
    (mode === 'keep' || mode === 'deepen') && keys.length && keys.length <= 4 &&
    (start || base || keys.includes('PSYC')) &&
    keys.every(f => Object.hasOwn(catalog.fields, f) && Object.hasOwn(REWARDS, priorities[f])),
    'Check the semester, fields and priorities.');
  return keys;
}

function eligibility(course, fields) {
  return fields.filter(f => course.direct.includes(f));
}

// Build a sparse binary programme. Rows below take two lists of unit columns,
// the left sum minus the right sum. More general costs are used for locking optima.
function build(catalog, preparation, input, fields) {
  const {courses, original, pool} = catalog;
  const {semester, priorities, mode} = input;
  const home = new Map(original.flatMap((codes, i) => codes.map(c => [c, i + 1])));
  const candidates = new Set(pool ? pool.keys() : home.keys());
  if (!pool) for (const [c, course] of Object.entries(courses)) {
    if (eligibility(course, fields).length) candidates.add(c);
  }
  for (const c of candidates) {
    if (courses[c].preq !== 'NONE') candidates.add(courses[c].preq);
  }
  const codes = [...candidates].sort();

  const starts = [0], indices = [], values = [], rowLower = [], rowUpper = [];
  const goals = Array.from({length: 7}, () => []);
  const [points, extra, kept, negativeGaps, same, negativeDistance, progression] = goals;
  function variable() {
    for (const goal of goals) goal.push(0);
    return points.length - 1;
  }
  function row(lower, positive, upper, negative = []) {
    indices.push(...positive, ...negative);
    for (const _ of positive) values.push(1);
    for (const _ of negative) values.push(-1);
    starts.push(indices.length);
    rowLower.push(lower);
    rowUpper.push(upper);
  }

  const placements = new Map(), credit = new Map(), firstYear = [], context = [];
  const during = (c, through = 6) => (placements.get(c) || []).filter(i => term[i] <= through);
  const term = [];
  for (const c of codes) {
    const old = home.get(c);
    const frozen = old <= semester || (input.start && !!old);
    const slots = [];
    for (const t of terms) {
      if (!courses[c].terms.includes(t) || (frozen ? t !== old : t <= semester)) continue;
      const i = variable();
      slots.push(i);
      term[i] = t;
      if (old) {
        kept[i] = 1;
        same[i] = Number(old === t);
        negativeDistance[i] = -Math.abs(old - t);
      }
      progression[i] = (t - 4) * (level(c) - 2);
      if (pool) {
        const preferred = pool.get(c);
        const direct = eligibility(courses[c], fields);
        // Prefer shared foundations and preserve the timing in the source examples.
        context[i] = 4 * preferred.length + 3 * preferred.includes(t)
          + 6 * direct.some(k => priorities[k] === 'primary')
          + 2 * direct.some(k => priorities[k] === 'secondary')
          - 70 * (level(c) === 3 && t <= 2) - 8 * (level(c) === 2 && t === 1);
      }
    }
    placements.set(c, slots);
    row(frozen ? 1 : 0, slots, 1);
  }
  for (const t of terms) row(4, codes.flatMap(c => during(c).filter(i => term[i] === t)), 4);
  row(1, during('ACCPPDE101', 2), 1);
  row(6, codes.filter(c => level(c) === 3).flatMap(c => during(c)), 24);

  for (const c of codes) {
    const eligible = eligibility(courses[c], fields);
    const slots = placements.get(c);
    if (!pool && !eligible.length && !home.has(c)) {
      // A new gateway with no direct credit needs a selected dependent.
      const dependents = codes.filter(k => courses[k].preq === c);
      row(-24, slots, 0, dependents.flatMap(k => during(k)));
    }
    const byField = new Map();
    credit.set(c, byField);
    if (eligible.length === 1) byField.set(eligible[0], slots);
    if (eligible.length > 1) {
      const assign = eligible.map(() => variable());
      eligible.forEach((f, j) => byField.set(f, [assign[j]]));
      row(0, assign, 0, slots);
    }

    const {preq} = courses[c];
    const prep = preparation[c];
    const gap = prep ? variable() : null;
    if (prep) negativeGaps[gap] = -1;
    for (const i of slots) {
      const t = term[i];
      if (preq !== 'NONE') row(-1, during(c, t), 0, during(preq, t - 1));
      if (prep) row(-24, during(c, t), 0, [gap, ...prep.flatMap(k => during(k, t - 1))]);
    }
  }

  for (const f of fields) {
    const priority = priorities[f];
    const all = codes.flatMap(c => credit.get(c).get(f) || []);
    if (pool) {
      // Reward an early encounter with each interest. Shared content can
      // introduce both subjects, but only one receives formal model credit.
      const early = variable();
      firstYear[early] = 1;
      row(-8, [early], 0, codes.filter(c => courses[c].direct.includes(f)).flatMap(c => during(c, 2)));
    }
    if (mode === 'deepen' && priority === 'primary') {
      for (const i of all) extra[i] = 1;
    }
    const count = REWARDS[priority].map(reward => {
      const i = variable();
      points[i] = reward;
      return i;
    });
    // Every marginal reward is positive. Optimality fills all attainable thresholds.
    row(-24, count, 0, all);
    for (let j = 1; j < count.length; j++) row(-1, [count[j]], 0, [count[j - 1]]);
    if (BONUS[priority]) {
      const advanced = codes.filter(c => level(c) >= LEVEL[priority]).flatMap(c => credit.get(c).get(f) || []);
      const bonus = variable();
      points[bonus] = BONUS[priority];
      row(-1, [bonus], 0, [count.at(-1)]);
      row(-24, [bonus], 0, advanced);
    }
  }

  const numCols = points.length, numRows = rowLower.length;
  const model = {
    numCols, numRows, sense: -1,
    colCost: points.map((p, i) => (p * 25 + extra[i]) * 25 + kept[i]),
    colLower: Array(numCols).fill(0), colUpper: Array(numCols).fill(1),
    integrality: Array(numCols).fill(1), rowLower, rowUpper,
    matrix: {numCols, numRows, format: 'csr', starts, indices, values},
  };
  // Total movement <= 120. Progression spans at most 2 * 4 * (3+2+1+0+1+2) = 72.
  const second = pool ? negativeGaps.map((g,i) =>
    g * 2000 + (firstYear[i] || 0) * 250 + (context[i] || 0) + progression[i] * 2)
    : negativeGaps.map((g, i) =>
    ((g * 25 + same[i]) * 121 + negativeDistance[i]) * 73 + progression[i]);
  return {model, goals, second, placements, term, credit};
}

const dot = (coefficients, x) => coefficients.reduce((s, a, i) => s + a * x[i], 0);

function optimize(highs, {model, goals, second}) {
  return highs.withModel(model, m => {
    m.options.set({
      output_flag: false, mip_abs_gap: 0, mip_rel_gap: 0,
      random_seed: 0, time_limit: 10,
    });
    function solve(cost) {
      m.run();
      ensure(m.getModelStatus() === highs.constants.modelStatus.optimal &&
        m.info.get('primal_solution_status') === highs.constants.solutionStatus.feasible &&
        m.info.get('mip_gap') === 0,
        'The planner could not confirm an optimal plan. Please try again.');
      const x = m.getSolution().colValue.map(v => {
        ensure(Math.abs(v) <= 1e-6 || Math.abs(v - 1) <= 1e-6);
        return Number(v > 0.5);
      });
      const {starts, indices, values} = model.matrix;
      for (let r = 0; r < model.numRows; r++) {
        let total = 0;
        for (let k = starts[r]; k < starts[r + 1]; k++) total += x[indices[k]] * values[k];
        ensure(total >= model.rowLower[r] && total <= model.rowUpper[r]);
      }
      ensure(Math.abs(m.getObjectiveValue() - dot(cost, x)) < 0.01);
      return x;
    }
    const first = solve(model.colCost);
    const fixed = goals.slice(0, 3).map(goal => dot(goal, first));
    fixed.forEach((value, j) => {
      const indices = [], values = [];
      goals[j].forEach((a, i) => {
        if (a) { indices.push(i); values.push(a); }
      });
      if (indices.length) m.addRow(value, value, {indices, values});
    });
    m.changeColsCost({kind: 'range', from: 0, to: model.numCols - 1}, second);
    const x = solve(second);
    const score = goals.slice(0, 6).map(goal => dot(goal, x));
    ensure(fixed.every((v, i) => v === score[i]));
    return {x, score};
  });
}

function unpack({original}, {placements, term, credit}, x) {
  const allocation = {};
  const plan = terms.map(() => Array(4).fill(null));
  const others = terms.map(() => []);
  for (const [code, slots] of placements) {
    for (const i of slots) {
      if (!x[i]) continue;
      const j = term[i] - 1, slot = original[j].indexOf(code);
      if (slot >= 0) plan[j][slot] = code;
      else others[j].push(code);
      for (const [f, columns] of credit.get(code)) {
        if (columns.some(k => x[k])) allocation[code] = f;
      }
    }
  }
  for (const [j, rest] of others.entries()) {
    // Codes were inserted alphabetically. Sort stably by level within the open slots.
    rest.sort((a, b) => level(a) - level(b));
    plan[j] = plan[j].map(c => c ?? rest.shift());
    ensure(rest.length === 0);
  }
  return {plan, allocation};
}

// Check the reconstructed result, including the reported objective, independently of
// the model's auxiliary variables. Never post an unverified plan to the interface.
function validate({original, courses}, preparation, input, fields, {plan, allocation, score}) {
  const {semester, priorities, mode} = input;
  const selected = plan.flat();
  ensure(selected.length === 24 && new Set(selected).size === 24);
  ensure(plan.slice(0, 2).flat().includes('ACCPPDE101') && selected.filter(c => level(c) === 3).length >= 6);
  const previous = new Set();
  let points = 0, extra = 0, kept = 0, gaps = 0, same = 0, distance = 0;
  plan.forEach((codes, i) => {
    ensure(codes.length === 4);
    codes.forEach((c, j) => {
      const course = courses[c];
      ensure(course && course.terms.includes(i + 1) && (course.preq === 'NONE' || previous.has(course.preq)));
      if (i < semester || original[i].includes(c)) ensure(original[i][j] === c);
      const old = original.findIndex(row => row.includes(c));
      if (old >= 0) {
        kept++;
        if (old === i) same++;
        distance += Math.abs(old - i);
      }
      const eligible = eligibility(course, fields);
      if (eligible.length) ensure(eligible.includes(allocation[c]));
      else {
        ensure(!Object.hasOwn(allocation, c));
        ensure(input.start || old >= 0 || selected.some(k => courses[k].preq === c));
      }
      if (preparation[c] && !preparation[c].some(k => previous.has(k))) gaps++;
    });
    codes.forEach(c => previous.add(c));
  });
  for (const f of fields) {
    const priority = priorities[f];
    const counted = selected.filter(c => allocation[c] === f);
    const rewards = REWARDS[priority];
    points += rewards.slice(0, counted.length).reduce((a, b) => a + b, 0);
    if (counted.length >= rewards.length && counted.some(c => level(c) >= LEVEL[priority])) {
      points += BONUS[priority];
    }
    if (mode === 'deepen' && priority === 'primary') extra += counted.length;
  }
  ensure([points, extra, kept, -gaps, same, -distance].every((v, i) => v === score[i]));
}

function checkBase(plan, courses) {
  ensure(Array.isArray(plan) && plan.length === 6);
  const previous = new Set();
  for (const [i,row] of plan.entries()) {
    ensure(Array.isArray(row) && row.length === 4);
    for (const c of row) {
      const course = courses[c];
      ensure(course?.terms.includes(i+1) && (course.preq === 'NONE' || previous.has(course.preq)));
    }
    row.forEach(c => previous.add(c));
  }
  ensure(previous.size === 24 && plan.slice(0,2).flat().includes('ACCPPDE101') &&
    [...previous].filter(c => level(c) === 3).length >= 6);
}

export function planDegree(highs, catalog, preparation, input, starts) {
  const fields = selection(input, catalog);
  if (input.start) {
    const pool = new Map();
    for (const f of fields) {
      const seed = starts[f].plan;
      checkBase(seed, catalog.courses);
      seed.forEach((row,i) => row.forEach(c => {
        if (!pool.has(c)) pool.set(c, []);
        pool.get(c).push(i+1);
      }));
    }
    const original = fields.length === 1 ? starts[fields[0]].plan : terms.map(() => []);
    catalog = {...catalog, original, pool};
  } else if (input.base) {
    checkBase(input.base, catalog.courses);
    catalog = {...catalog, original:input.base};
  }
  const problem = build(catalog, preparation, input, fields);
  const {x, score} = optimize(highs, problem);
  const result = {...unpack(catalog, problem, x), score, status: 'optimal'};
  validate(catalog, preparation, input, fields, result);
  if (input.start) {
    ensure(result.plan.flat().every(c => catalog.pool.has(c)));
    const kept = catalog.original.flat().length;
    if (kept) ensure(result.score[4] === 24);
  }
  return result;
}
