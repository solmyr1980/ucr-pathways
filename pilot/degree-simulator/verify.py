"""Recompute the pilot's academic checks without importing its solver or generator."""
import argparse
import hashlib
import itertools
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TERMS = ('2026h2', '2027h1', '2027h2', '2028h1', '2028h2', '2029h1')
SUBJECTS = ('neuro', 'soc', 'econ', 'ai', 'env', 'film')
PREFS = ('psych', 'equal', 'new')
PPD = 'ACCPPDE101'
WORKBOOK = ROOT / 'data/reference/ucr_courses_enriched.xlsx'
BLOB = '22783315e6d5510522d16a72281859dd62a05294'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    def no_duplicates(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), f'Duplicate JSON key in {path}')
        return obj
    return json.loads(path.read_text(encoding='utf8'), object_pairs_hook=no_duplicates)


def reference():
    data = WORKBOOK.read_bytes()
    blob = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
    require(blob == BLOB, f'Workbook changed ({blob}). Review the mapping and revalidate the cohort.')
    wb = openpyxl.load_workbook(WORKBOOK, data_only=True)
    rows = wb.active.values
    columns = next(rows)
    require(set(TERMS) <= set(columns), 'Cohort falls outside planning horizon')
    require(len(columns) == len(set(columns)), 'Duplicate workbook header')
    courses = {}
    for row in rows:
        if not any(row):
            continue
        item = dict(zip(columns, row))
        code = item['osiris']
        require(code and code not in courses, f'Invalid or repeated course code {code}')
        courses[code] = item
    wb.close()
    return courses


def flatten(plan):
    return [c for term in plan for c in term]


def check_prefix(plan, original, completed):
    require(plan[:completed] == original[:completed], 'Changed completed semester or course order')


def check_schedule(plan, ref):
    require(len(plan) == 6 and all(len(term) == 4 for term in plan), 'Expected 6 × 4 courses')
    taken = set()
    for term, row in zip(TERMS, plan):
        for code in row:
            require(code in ref, f'Unknown course {code}')
            require(ref[code][term] == 'X', f'{code} unavailable in {term}')
            need = ref[code]['preq1']
            require(need == 'NONE' or need in taken, f'{code} missing prerequisite {need} in {term}')
        taken.update(row)
    require(len(taken) == 24 and len(taken) * 7.5 == 180, 'Invalid distinct courses or credits')
    require(PPD in flatten(plan[:2]), 'Missing first-year PPD')
    require(sum(c[-3] == '3' for c in taken) >= 6, 'Too few advanced courses')


def fixture(label, plan):
    semesters = [{'term': term, 'courses': [{'code': c, 'credits': 7.5} for c in row]}
                 for term, row in zip(TERMS, plan)]
    return {'programmes': [{'family': 'ucr', 'id': label, 'schedule': {'semesters': semesters}}]}


def validator(records):
    with tempfile.TemporaryDirectory() as work:
        paths = []
        for label, record in records.items():
            path = Path(work) / f'{label}.json'
            path.write_text(json.dumps(record), encoding='utf8')
            paths.append(str(path))
        return subprocess.run([sys.executable, str(ROOT / 'scripts/validate-course-feasibility.py'), *paths],
                              capture_output=True, text=True, check=False)


def test_fixtures(plans, ref):
    positive = validator({k: fixture(k, v) for k, v in plans.items()})
    require(positive.returncode == 0 and positive.stdout.startswith('91 canonical records pass'),
            positive.stdout + positive.stderr)
    print(positive.stdout.strip())
    # Inject one invalid credit per fixture. Each filename must appear in the error report.
    broken = {k: fixture(k, v) for k, v in plans.items()}
    for record in broken.values():
        record['programmes'][0]['schedule']['semesters'][0]['courses'][0]['credits'] = 0
    probe = validator(broken)
    require(probe.returncode != 0 and all(f'{k}.json:' in probe.stderr for k in plans),
            'Shared validator skipped a fixture')
    print('Shared validator rejected all 91 individually labelled credit mutations.')

    original = plans['original']
    # Preserve the remaining constraints. Introduce a course missing a prerequisite or an off-term course.
    tests = {}
    for label, old, new, expected in [
        ('prerequisite', 'GOSPHIL214', 'BENLEAD211', 'missing prerequisite'),
        ('availability', 'DISDATA111', 'GOSHIST112', 'unavailable'),
    ]:
        bad = [[new if c == old else c for c in row] for row in original]
        try:
            check_schedule(bad, ref)
        except ValueError as exc:
            require(expected in str(exc), f'{label} failed for wrong reason: {exc}')
        else:
            raise ValueError(f'Accepted broken {label}')
        tests[label] = fixture(label, bad)
    unexpected = [row[:] for row in original]
    unexpected[0].reverse()
    check_schedule(unexpected, ref)
    try:
        check_prefix(unexpected, original, 1)
    except ValueError as exc:
        require('Changed completed' in str(exc), str(exc))
    else:
        raise ValueError('Accepted changed frozen prefix')
    negative = validator(tests)
    require(negative.returncode != 0 and 'prerequisite.json: prerequisite/' in negative.stderr
            and 'prerequisite BENGATE102' in negative.stderr and 'availability.json: availability/' in negative.stderr
            and 'GOSHIST112 not planned' in negative.stderr, negative.stderr)
    print('Rejected broken prerequisite, unavailable offering and reordered completed semester.')


LEVELS = ('None', 'Explore', 'Develop', 'Focus', 'Specialize')
GATEWAYS = {
    'psych': {'BENGATE102'}, 'neuro': {'HCBGATE102'}, 'econ': {'BENGATE101', 'BENGATE102'},
    'ai': {'DISGATE101', 'DISGATE102'}, 'env': {'ENSGATE101', 'ENSGATE201'},
}


def outcome(plan, field, mapping):
    direct = [(i, c) for i, row in enumerate(plan) for c in row if mapping[c]['direct'] == field]
    count = len(direct)
    advanced = [i for i, c in direct if c[-3] == '3']
    first = [i for i, c in direct if c[-3] != '3']
    first += [i for i, row in enumerate(plan) if GATEWAYS.get(field, set()).intersection(row)]
    progression = bool(first and advanced and min(first) < max(advanced))
    if progression and count >= 7 and len(advanced) >= 2:
        depth = 4
    elif progression and count >= 5:
        depth = 3
    elif count >= 3 and any(c[-3] == '2' for _, c in direct):
        depth = 2
    else:
        depth = int(count > 0)
    return depth, count, len(advanced)


def stats(score):
    depth, count, advanced = score
    return {'n': count, 'advanced': advanced, 'depth': LEVELS[depth]}


def preferences(p, q):
    return {'psych': p[1] > q[1] and p[0] >= q[0],
            'new': q[1] > p[1] and q[0] >= p[0],
            'equal': p[1] > 0 and p[:2] == q[:2]}


def changes(plan, original):
    base = {c: i for i, row in enumerate(original) for c in row}
    now = {c: i for i, row in enumerate(plan) for c in row}
    common = base.keys() & now.keys()
    return len(common), sum(now[c] != base[c] for c in common)


def objective(pref, p, q, kept, _moved):
    if pref == 'new':
        goal = q + p
    elif pref == 'psych':
        goal = p + q
    else:
        goal = tuple(map(min, p, q)) + (p[1] + q[1], -abs(p[1] - q[1]), p[2] + q[2], p[0] + q[0])
    return goal + (kept,)  # Subsequent tie-breaks depend on advisory sequencing.


def check_choices(plans, mapping, review):
    original = plans['original']
    labels = defaultdict(list)
    goals = Counter()
    same = Counter()
    expected = {}
    alternatives = list(itertools.product(SUBJECTS, range(1, 6), PREFS))
    require(set(plans) == {'original', *(f'{s}-{n}-{p}' for s, n, p in alternatives)}, 'Incorrect case keys')
    for key, plan in plans.items():
        labels[tuple(map(tuple, plan))].append(key)
    for field in SUBJECTS:
        # A later choice could have been made earlier simply by keeping more terms.
        # Compare against every compatible example for that field, including the original.
        scores = {key: (outcome(plan, 'psych', mapping), outcome(plan, field, mapping), *changes(plan, original))
                  for key, plan in plans.items() if key == 'original' or key.startswith(field + '-')}
        for n in range(1, 6):
            keys = [f'{field}-{n}-{pref}' for pref in PREFS]
            same[len({tuple(map(tuple, plans[k])) for k in keys})] += 1
            for key, pref in zip(keys, PREFS):
                plan = plans[key]
                check_prefix(plan, original, n)
                require(all(term.index(c) == base.index(c) for term, base in zip(plan, original)
                            for c in set(term).intersection(base)), f'{key}: unchanged card shifted within a term')
                p, q, kept, moved = scores[key]
                met = preferences(p, q)[pref]
                expected[key] = {'psych': stats(p), 'other': stats(q), 'kept': kept, 'moved': moved, 'met': met}
                goals[pref] += int(met)
                best = objective(pref, *scores[key])
                for candidate, score in scores.items():
                    if plans[candidate][:n] == original[:n]:
                        require(objective(pref, *score) <= best,
                                f'{key} dominated under {pref} priority by {candidate}: {scores[key]} vs {score}')
                if review:
                    print(f'{key:15}', p, q, 'kept', kept, 'moved', moved, 'met', met)
    print(f'{len(labels)} distinct schedules including the original, '
          f'{len(set(tuple(map(tuple, p)) for k, p in plans.items() if k != "original"))} among transitions.')
    print('Distinct schedules across preferences for each of the 30 subject/term pairs:', dict(same))
    print('Goals met (out of 30 per preference):', dict(goals))
    if review:
        for i, (plan, keys) in enumerate(labels.items()):
            print(i, ', '.join(keys))
            for term, row in zip(TERMS, plan):
                print(term, *row)
    return expected


def check_mapping(plans, mapping, ref):
    fields = {'psych', *SUBJECTS}
    require({m['direct'] for m in mapping.values() if m['direct']} == fields, 'Missing or unknown field')
    require(mapping[PPD]['direct'] is None, 'PPD cannot count toward depth')
    for code, role in mapping.items():
        require(code in ref and (ref[code]['profile'] or ref[code]['description2']), f'No evidence for {code}')
        require(code == PPD or role['why'].strip(), f'Missing rationale for {code}')
        require(set(role['overlap'] + role['supports']) <= fields, f'Unknown secondary field for {code}')
        require(role['direct'] not in role['overlap'], f'Primary field repeated as overlap for {code}')
    for key, plan in plans.items():
        interests = {'psych', key.split('-')[0]}
        for code in flatten(plan):
            role = mapping[code]
            require(code == PPD or interests.intersection({role['direct'], *role['supports'], *role['overlap']}),
                    f'{key}: {code} unrelated to either subject')


def check_public(path, plans, expected, mapping, ref):
    data = read_json(path)
    require(set(data['cases']) == set(expected), 'Missing or extra public cases')
    original = plans['original']
    require(data['plans'][0] == original, 'Public original differs from frozen original')
    seen = {0}
    baseline = {s: stats(outcome(original, s, mapping)) for s in ('psych', *SUBJECTS)}
    require(data['baseline'] == baseline, f'Incorrect baseline, expected {baseline}')
    for key, result in expected.items():
        actual = data['cases'][key]
        ix = actual['plan']
        require(type(ix) is int and 0 <= ix < len(data['plans']), f'{key}: invalid schedule index')
        seen.add(ix)
        require(data['plans'][ix] == plans[key], f'{key}: public schedule differs from solver output')
        for field, value in result.items():
            require(actual[field] == value and type(actual[field]) is type(value),
                    f'{key}: expected {field} = {value}, got {actual[field]}')
    require(len(seen) == len(data['plans']) == len({tuple(map(tuple, p)) for p in plans.values()}),
            'Duplicate or unused public schedule')
    require(set(data['courses']) == {c for plan in plans.values() for c in flatten(plan)}, 'Course list mismatch')
    for code, course in data['courses'].items():
        source = ref[code]
        require(course['name'] == source['name'].strip() and course['preq'] == source['preq1'], f'{code}: name/prereq')
        require(course['description'] == (source['profile'] or source['description2']).strip(), f'{code}: description')
        for prop in ('direct', 'why', 'overlap', 'supports'):
            require(course[prop] == mapping[code][prop], f'{code}: altered {prop}')
    print(f'Public data verified: {len(data["courses"])} courses, original and 90 cases.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--public', type=Path, default=ROOT / 'degree-simulator/plans.json',
                        help='path to staged plans.json')
    source.add_argument('--model-only', action='store_true', help='before exporting public data')
    parser.add_argument('--review', action='store_true', help='print all scores and distinct schedules')
    args = parser.parse_args()
    ref = reference()
    mapping = read_json(HERE / 'mapping.json')
    solutions = read_json(HERE / 'solutions.json')
    require(len(solutions) == 90, 'Expected exactly 90 solver outputs')
    frozen = hashlib.sha256((HERE / 'original.json').read_bytes()).hexdigest()
    require(frozen == 'b66c46b6d5055206d7c5a0497aaa059b74a1970e39a88be872c880a635ca0bab', 'Original changed')
    plans = {'original': read_json(HERE / 'original.json'), **solutions}
    for key, plan in plans.items():
        try:
            check_schedule(plan, ref)
        except ValueError as exc:
            raise ValueError(f'{key}: {exc}') from exc
    check_mapping(plans, mapping, ref)
    expected = check_choices(plans, mapping, args.review)
    test_fixtures(plans, ref)
    if not args.model_only:
        check_public(args.public, plans, expected, mapping, ref)


if __name__ == '__main__':
    main()
