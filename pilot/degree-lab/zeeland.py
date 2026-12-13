"""Generate and validate the 128 Zeeland perspective selections. No network access."""
import argparse
import ast
import json
from collections import defaultdict

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from build import ROOT, TERMS, read_workbook, require
from reference import SITE, academic, terms
from zeeland_pool import FOUNDATIONS, GROUPS, OVERLAP, POOL, STEPS

OUT = SITE / 'zeeland.json'
SLIDES = ROOT / 'pilot/curriculum-video/degree-choice'
ALL = 127
BIT = {group['key']: group['bit'] for group in GROUPS} | {'core': 0}
ANCHORS = {
    'env': 'ENSGATE101 ENSENVI112 ENSSUST111 ENSENVI211 ENSDELT111 ENSDELT211',
    'econ': 'BENECON111 BENECON311',
    'math': 'DISGATE102 DISMATH314',
    'phil': 'GOSPHIL111 GOSPHIL212',
    'law': 'GOSGATE102',
    'poli': 'GOSPOLI312',
    'soc': 'GOSSOCI215',
    'comm': 'MCCCOMM212',
    'core': 'ACCPPDE101',
}


def literal(path, name):
    """Check the slide labels, reveal order and codes without loading the drawing stack."""
    for node in ast.parse((SLIDES / path).read_text(encoding='utf8')).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == name:
            return node.value
    raise ValueError(f'Missing {name} in {path}')


def deck():
    data = academic.read_json(SLIDES / 'schedules.json')['programmes'][3]
    rows = data['schedule']['semesters']
    require(data['id'] == 'ucr-4' and [r['term'] for r in rows] == TERMS, 'Review slide cohort')
    plan = [[c['code'] for c in r['courses']] for r in rows]
    blocks = {ast.literal_eval(row.elts[0]): ast.literal_eval(row.elts[3])
              for row in literal('student_stories.py', 'INVESTIGATE_BLOCKS').elts}
    reveals = ast.literal_eval(literal('presentation/stories.py', 'INVESTIGATE_ROWS'))
    for (step, label, keys), group in zip(sum(reveals, ()), GROUPS, strict=True):
        expected = {c for k in keys for c in blocks[k]}
        selected = {c for c in terms(plan) if POOL[c]['group'] == group['key']}
        require((step, label) == (group['step'], group['label']) and expected == selected,
                f'Check {label} against the live presentation')
    return data['label'], plan


def active(mask):
    return {key for key, bit in BIT.items() if not bit or mask & bit}


def required(mask):
    return {c for group in active(mask) for c in ANCHORS[group].split()}


def candidates(mask):
    groups = active(mask)
    codes = {c for c, course in POOL.items() if course['weight'] and course['group'] in groups}
    if 'math' not in groups and 'econ' in groups:
        codes.add('BENGATE102')       # earlier formal prerequisite for Public Economics
        codes.discard('BENECON312')   # econometrics would independently pursue statistical methods
    if 'phil' not in groups:
        codes.discard('GOSPOLI111')   # use comparative politics to prepare for public policy
    return codes


def insufficient(codes, catalog):
    advanced = sum(c[-3] == '3' for c in codes)
    if len(codes) < 24:
        return (f'With these choices, the courses in this example fill only {len(codes)} of 24 places.')
    if advanced < 6:
        return (f'These choices leave only {advanced} relevant 300-level courses in this example. '
                'A full degree needs at least six.')
    for season, offered in [('autumn', TERMS[::2]), ('spring', TERMS[1::2])]:
        count = sum(any(catalog[c][t] == 'X' for t in offered) for c in codes)
        if count < 12:
            return (f'Only {count} of the courses that fit your choices run in {season}. '
                    f'The three {season} semesters need 12 different courses.')
    return None


def alternative(mask, catalog, original, prep):
    """A placement MILP using the same HiGHS backend as the other starting plans."""
    codes = candidates(mask)
    reason = insufficient(codes, catalog)
    if reason:
        return dict(reason=reason)
    fixed = required(mask)
    home = terms(original)
    places = []
    by_code, by_term = defaultdict(list), defaultdict(list)
    for code in sorted(codes):
        for t, term in enumerate(TERMS, 1):
            if catalog[code][term] == 'X' and (code != academic.PPD or t <= 2):
                by_code[code].append(len(places))
                by_term[t].append(len(places))
                places.append((code, t))
    rows, lo, hi = [], [], []

    def bound(positive, lower, upper, negative=()):
        row = np.zeros(len(places))
        row[list(positive)] = 1
        row[list(negative)] = -1
        rows.append(row)
        lo.append(lower)
        hi.append(upper)

    for t in range(1, 7):
        bound(by_term[t], 4, 4)
    for c in sorted(codes):
        bound(by_code[c], int(c in fixed), 1)
        pre = catalog[c]['preq1']
        # The alternatives are authored examples. Screen their progression separately
        # from formal eligibility, just as for the single-subject starting plans.
        for pool in ([[pre]] if pre != 'NONE' else []) + ([prep[c]] if c in prep else []):
            for i in by_code[c]:
                before = [j for d in pool for j in by_code[d] if places[j][1] < places[i][1]]
                bound([i], -np.inf, 0, before)
    bound((i for i, (c, _) in enumerate(places) if c[-3] == '3'), 6, 24)
    weights = []
    for c, t in places:
        level = int(c[-3])
        score = 20 * POOL[c]['weight'] + 35 * (c in home) + 10 * (t == home.get(c))
        score += (t - 4) * (level - 2) - abs(t - home.get(c, t))
        score -= 400 * (t <= 2 and level == 3) + 80 * (t == 1 and level == 2)
        weights.append(score)
    rules = LinearConstraint(np.array(rows), lo, hi)
    result = milp(-np.array(weights), integrality=1, bounds=Bounds(0, 1),
                  constraints=rules, options={'mip_rel_gap': 0})
    require(result.status != 2, f'Review the timing conflict for {mask} and explain it before release')
    require(result.success and result.mip_gap == 0, f'Uncertified result for {mask}: {result.message}')
    x = np.rint(result.x).astype(int)
    require(np.allclose(x, result.x, atol=1e-6, rtol=0) and np.all((x == 0) | (x == 1))
            and np.all(rules.A @ x >= rules.lb) and np.all(rules.A @ x <= rules.ub)
            and abs(result.fun + weights @ x) < 1e-5, f'Invalid solution {mask}')
    plan = []
    for t, before in enumerate(original, 1):
        chosen = {places[i][0] for i in by_term[t] if x[i]}
        fill = iter(sorted(chosen - set(before), key=lambda code: (code[-3], code)))
        plan.append([c if c in chosen else next(fill) for c in before])
    return dict(terms=plan)


def adjustments(plans, mask):
    """Offer up to three minimum-size additions that preserve every choice."""
    # Offer distinct cost/risk, justice and public engagement routes when starting fresh.
    examples = (3, 40, 80) if mask == 0 else ()
    options = sorted((i for i, p in enumerate(plans) if 'terms' in p and i & mask == mask),
                     key=lambda i: (i.bit_count(), i not in examples, i))
    return [i for i in options if i.bit_count() == options[0].bit_count()][:3]


def compile_plans():
    _, _, catalog = read_workbook()
    require(POOL.keys() <= catalog.keys(), 'Review candidate courses')
    question, original = deck()
    prep = academic.read_json(SITE / 'preparation.json')
    # Prefer earlier relevant introductions even where they are not formal requirements.
    prep.update({
        'ENSDELT211': ['ENSDELT111'],
        'GOSPHIL212': ['GOSPHIL111'],
        'HCBPSYC211': ['BENGATE102'],
    })
    plans = [alternative(mask, catalog, original, prep) for mask in range(ALL)] + [dict(terms=original)]
    for mask, item in enumerate(plans):
        if 'terms' not in item:
            item['fixes'] = adjustments(plans, mask)
    # Re-read the workbook separately and run the canonical validator before writing.
    ref = academic.reference()
    records = {}
    for mask, item in enumerate(plans):
        if 'terms' in item:
            academic.check_schedule(item['terms'], ref)
            key = f'zeeland-{mask}'
            records[key] = academic.fixture(key, item['terms'])
    validated = academic.validator(records)
    require(validated.returncode == 0 and validated.stdout.startswith(f'{len(records)} canonical records pass'),
            validated.stdout + validated.stderr)
    print(validated.stdout.strip())
    courses = {c: {key: value for key, value in course.items() if key != 'weight'}
               for c, course in POOL.items()}
    return dict(question=question, foundations=FOUNDATIONS, overlap=OVERLAP, groups=GROUPS, steps=STEPS,
                courses=courses, plans=plans)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare the existing asset with a fresh build.')
    args = parser.parse_args()
    data = compile_plans()
    content = (json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    if args.check:
        require(content == OUT.read_bytes(), 'Rebuild zeeland.json')
    else:
        OUT.write_bytes(content)
