"""Compile the validated schedules and course evidence into the single public data file."""
import json
from pathlib import Path
from solve import inputs, SUBJECTS, GATES

HERE = Path(__file__).resolve().parent
DEST = HERE.parents[1] / 'degree-simulator'
LEVELS = ['None', 'Explore', 'Develop', 'Focus', 'Specialize']


def courses_by_term(plan):
    return {code: i for i, row in enumerate(plan) for code in row}


def measure(terms, subject, mapping):
    direct = [c for c in terms if mapping[c]['direct'] == subject]
    advanced = [c for c in direct if c[-3] == '3']
    preparation = {c for c in direct if c not in advanced} | GATES.get(subject, set())
    sequence = any(terms.get(p, 6) < terms[a] for a in advanced for p in preparation)
    n = len(direct)
    if n >= 7 and len(advanced) >= 2 and sequence:
        rank = 4
    elif n >= 5 and advanced and sequence:
        rank = 3
    elif n >= 3 and any(c[-3] == '2' for c in direct):
        rank = 2
    else:
        rank = int(n > 0)
    return dict(n=n, advanced=len(advanced), depth=LEVELS[rank])


def matches(psych, other, pref):
    p, q = psych['n'], other['n']
    a, b = LEVELS.index(psych['depth']), LEVELS.index(other['depth'])
    if pref == 'equal':
        return p == q and p > 0 and a == b
    if pref == 'new':
        return q > p and b >= a
    return p > q and a >= b


def compile_data():
    ref, original, mapping = inputs()
    solutions = json.loads((HERE / 'solutions.json').read_text('utf8'))
    base = courses_by_term(original)
    baseline = {s: measure(base, s, mapping) for s in ('psych', *SUBJECTS)}
    plans, cases, used = [original], {}, set(base)
    for key, plan in sorted(solutions.items()):
        subject, completed, pref = key.split('-')
        if plan[:int(completed)] != original[:int(completed)]:
            raise ValueError(f'Prefix mismatch: {key}')
        if plan not in plans:
            plans.append(plan)
        revised = courses_by_term(plan)
        used.update(revised)
        common = base.keys() & revised.keys()
        psych = measure(revised, 'psych', mapping)
        other = measure(revised, subject, mapping)
        cases[key] = dict(plan=plans.index(plan), psych=psych, other=other,
                          kept=len(common), moved=sum(base[c] != revised[c] for c in common),
                          met=matches(psych, other, pref))
    courses = {}
    for c in sorted(used):
        source = ref[c]
        courses[c] = dict(name=source['name'].strip(), preq=source['preq1'],
                          description=(source.get('profile') or source['description2']).strip(),
                          **mapping[c])
    return dict(courses=courses, plans=plans, cases=cases, baseline=baseline)


if __name__ == '__main__':
    data = compile_data()
    DEST.mkdir(exist_ok=True)
    (DEST / 'plans.json').write_bytes((json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
    print(len(data['cases']), 'choices,', len(data['plans']), 'unique schedules including original')
