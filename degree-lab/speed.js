function showResults(output, times, differences) {
  const sorted = times.slice().sort((a, b) => a - b);
  const n = sorted.length;
  const median = (sorted[n / 2 - 1] + sorted[n / 2]) / 2;
  const count = value => `${value} of ${n}`;
  const under = limit => count(times.filter(ms => ms < limit).length);
  const table = document.createElement('table');
  table.className = 'test-metrics';
  table.setAttribute('aria-label', 'Calculation times and score checks');
  for (const [label, value] of [
    ['Median time', `${median.toFixed(1)} ms`],
    ['Slowest plan', `${sorted.at(-1).toFixed(1)} ms`],
    ['Under 500 ms', under(500)],
    ['Under 2,000 ms', under(2000)],
    ['All six scores matched', count(n - differences.length)],
  ]) {
    const row = table.insertRow();
    const heading = document.createElement('th');
    heading.scope = 'row';
    heading.textContent = label;
    row.append(heading);
    row.insertCell().textContent = value;
  }
  output.replaceChildren(table);
  if (differences.length) {
    const note = document.createElement('p');
    note.className = 'fine';
    note.textContent = `The following examples gave different scores — ${differences.join(', ')}.`;
    output.append(note);
  }
}

// Reuse the loaded worker, sending fresh requests without changing the displayed plan.
export function setupSpeedTest(solve, tests) {
  const open = document.querySelector('#speed');
  const dialog = document.querySelector('#test-dialog');
  const run = document.querySelector('#run-test');
  const output = document.querySelector('#test-output');
  let generation = 0;

  function finish() {
    output.removeAttribute('aria-busy');
    run.disabled = false;
    run.textContent = 'Run again';
  }

  open.disabled = false;
  open.onclick = () => {
    dialog.showModal();
    run.focus();
  };
  dialog.onclose = () => {
    // Let an in-flight solve finish, discard it and skip any remaining requests.
    generation++;
    if (run.disabled) {
      output.textContent = 'Test stopped.';
      finish();
    }
  };
  run.onclick = async () => {
    const current = ++generation;
    const times = [], differences = [];
    run.disabled = true;
    run.textContent = 'Running…';
    output.setAttribute('aria-busy', 'true');
    try {
      if (tests?.length !== 12) throw new Error('Missing examples');
      for (const [i, {input, expected}] of tests.entries()) {
        output.textContent = `Calculating plan ${i + 1} of ${tests.length}…`;
        const start = performance.now();
        const result = await solve(input);
        const elapsed = performance.now() - start;
        if (current !== generation || !dialog.open) return;
        if (result.status !== 'optimal') throw new Error('Unverified solution');
        times.push(elapsed);
        if (result.score?.length !== 6 || expected.length !== 6 ||
            !expected.every((score, j) => score === result.score[j])) {
          differences.push(i + 1);
        }
      }
      showResults(output, times, differences);
    } catch {
      if (current === generation) output.textContent = 'The test could not finish. Please try again.';
    } finally {
      if (current === generation && dialog.open) finish();
    }
  };
}
