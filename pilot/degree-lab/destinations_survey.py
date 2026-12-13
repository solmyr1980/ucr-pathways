"""Measure coverage on regenerated Degree Lab plans with the local browser worker."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from benchmark import HARNESS, START, serve
from reference import academic

SITE = Path(__file__).resolve().parents[2] / 'degree-lab'


def read(name):
    return json.loads((SITE / f'{name}.json').read_text(encoding='utf-8'))


def survey(page):
    starts = read('starts')
    ref = academic.reference()
    fixtures = {}
    # Sensitivity test in memory. Keep the actual client file untouched.
    model = (SITE / 'destinations.js').read_text(encoding='utf-8')
    threshold = 'some(s => depth[s] >= 3)'
    assert model.count(threshold) == 1
    weaker = model.replace(threshold, 'some(s => depth[s] >= 2)')
    page.route('**/weaker.js', lambda route: route.fulfill(content_type='application/javascript', body=weaker))
    page.evaluate(START)
    page.evaluate("""async () => {
        const {destinations} = await import('./destinations.js');
        const {destinations: relaxed} = await import('./weaker.js');
        window.matchDegree = plan => [destinations(plan), relaxed(plan)];
    }""")
    counts, matches, extra = Counter(), Counter(), Counter()

    def check(mode, plan, example=None):
        academic.check_schedule(plan, ref)
        label = f'degree-{len(fixtures)}'
        fixtures[label] = academic.fixture(label, plan)
        data, relaxed = page.evaluate('plan => matchDegree(plan)', plan)
        if not (data['programmes'] or data['employers']) and (relaxed['programmes'] or relaxed['employers']):
            extra[mode] += 1
        counts[mode] += 1
        matches[mode] += int(bool(data['programmes'] or data['employers']))
        if example:
            print(example, len(data['programmes']), 'programmes,', len(data['employers']), 'employers')
        return data

    def solve(fields, **kw):
        args = dict(mode='keep', priorities=dict.fromkeys(fields, 'primary'), **kw)
        return page.evaluate('input=>runCase(input)', args)['result']['plan']

    for field in starts:
        direct = solve([field], start=True, semester=0)
        assert direct == starts[field]['plan']
        check('Focus', direct, field if field in ('BIOM', 'PSYC') else None)
        if field != 'PSYC':
            revised = solve([field], changeFocus=True, semester=2, base=starts['PSYC']['plan'])
            check('Change', revised, 'Switch to ' + field if field in ('PHIL', 'BIOM') else None)
    for pair in combinations(starts, 2):
        combined = solve(pair, start=True, semester=0)
        check('Combine', combined, 'Computing and film' if set(pair) == {'COMP', 'MEDI'} else None)
    for n, opening in enumerate(read('explore')):
        for field in starts:
            explored = solve([field], prefix=opening['plan'][:1], semester=1)
            check('Explore', explored, 'Explore to ' + field if n == 0 and field in ('BIOM', 'PSYC') else None)
    for mask, item in enumerate(read('zeeland')['plans']):
        if 'terms' in item:
            check('Investigate', item['terms'], 'Guided' if mask == 127 else None)
    for mode in counts:
        print(mode, matches[mode], 'with at least one example in', counts[mode], 'cases')
    print('Additional plans with examples at a two-unit threshold', dict(extra))
    validation = academic.validator(fixtures)
    assert validation.returncode == 0 and validation.stdout.startswith(f'{len(fixtures)} canonical records pass')
    print(validation.stdout.strip())


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--chromium')
    options = args.parse_args()
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=options.chromium)
        page = browser.new_page()
        page.goto(url + HARNESS)
        survey(page)
        browser.close()
