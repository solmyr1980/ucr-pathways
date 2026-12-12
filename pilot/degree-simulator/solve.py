"""Generate the 90 schedules offline. See solver.md for objectives and scope."""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import openpyxl
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
WORKBOOK = HERE.parents[1] / 'data/reference/ucr_courses_enriched.xlsx'
BLOB = '22783315e6d5510522d16a72281859dd62a05294'
FROZEN = 'b66c46b6d5055206d7c5a0497aaa059b74a1970e39a88be872c880a635ca0bab'
TERMS = ('2026h2', '2027h1', '2027h2', '2028h1', '2028h2', '2029h1')
SUBJECTS = ('neuro', 'soc', 'econ', 'ai', 'env', 'film')
GATES = {'psych': {'BENGATE102'}, 'neuro': {'HCBGATE102'}, 'econ': {'BENGATE101', 'BENGATE102'},
         'ai': {'DISGATE101', 'DISGATE102'}, 'env': {'ENSGATE101', 'ENSGATE201'}}

# Prefer at least one of the indicated preparation courses before the target.
# No penalty creates an extra formal prerequisite.
PREFER_BEFORE = {
    'HCBPSYC313': ['HCBPSYC211'], 'HCBPSYC312': ['HCBPSYC212'], 'HCBPSYC315': ['HCBPSYC314'],
    'HCBCOGN311': ['HCBCOGN112', 'HCBCOGN212'], 'BENECON314': ['BENECON212'],
    'GOSSOCI214': ['GOSSOCI111'], 'GOSSOCI311': ['GOSSOCI214', 'GOSSOCI111'],
    'DISDATA311': ['DISDATA211'], 'DISDATA212': ['DISGATE101'],
    'MCCMEDI311': ['MCCMEDI111'], 'MCCMEDI312': ['MCCMEDI111'], 'MCCLITR311': ['MCCMEDI111'],
    'ENSECOL312': ['ENSECOL212'],
    'ENSECOL311': ['ENSECOL111', 'ENSECOL212'], 'ENSENVI312': ['ENSENVI111', 'ENSGATE101'],
}


def inputs():
    raw = WORKBOOK.read_bytes()
    if hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() != BLOB:
        raise ValueError('Changed course evidence. Review the reference, cohort and mapping first.')
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    rows = wb.active.values
    headers = next(rows)
    if not set(TERMS) <= set(headers) or len(headers) != len(set(headers)):
        raise ValueError('Incomplete cohort coverage or duplicate columns')
    courses = {}
    for row in rows:
        item = dict(itertools.zip_longest(headers, row))
        c = item['osiris']
        if not c or c in courses:
            raise ValueError(f'Invalid course key {c}')
        courses[c] = item
    wb.close()
    original = (HERE / 'original.json').read_bytes()
    if hashlib.sha256(original).hexdigest() != FROZEN:
        raise ValueError('The original has changed. Check and freeze it before optimizing.')
    return courses, json.loads(original), json.loads((HERE / 'mapping.json').read_text('utf8'))


# Sparse linear forms with integer coefficients.
class Expr(dict):
    def __add__(self, other):
        result = self.copy()
        for i, a in other.items():
            result[i] = result.get(i, 0) + a
        return Expr(result)

    def __sub__(self, other):
        return self + other * -1

    def __mul__(self, scale):
        return Expr({i: scale * a for i, a in self.items()})

    def value(self, x):
        return sum(a * int(x[i]) for i, a in self.items())


def total(exprs):
    return sum(exprs, Expr())


class Model:
    def __init__(self):
        self.bounds = []
        self.rows = []

    def var(self, upper=1):
        self.bounds.append(upper)
        return Expr({len(self.bounds) - 1: 1})

    def limit(self, expr, lower=-np.inf, upper=np.inf):
        self.rows.append((expr, lower, upper))

    def minimum(self, a, b, bound):
        m = self.var(bound)
        self.limit(m - a, upper=0)
        self.limit(m - b, upper=0)
        return m

    def maximize(self, criteria):
        # One unit in a higher position outweighs every lower position combined.
        score = Expr()
        for expr, span in criteria:
            score = score * (span + 1) + expr
        mat = np.zeros((len(self.rows), len(self.bounds)))
        for j, (row, _, _) in enumerate(self.rows):
            for i, coef in row.items():
                mat[j, i] = coef
        _, lo, hi = zip(*self.rows)
        objective = [-score.get(i, 0) for i in range(len(self.bounds))]
        r = milp(objective, integrality=1, bounds=Bounds(0, self.bounds),
                 constraints=LinearConstraint(mat, lo, hi), options={'mip_rel_gap': 0})
        if r.status != 0 or r.mip_gap != 0:
            raise RuntimeError(f'No certified optimum. Stop without publishing. {r.message}')
        x = np.rint(r.x).astype(int)
        if (np.max(np.abs(x - r.x)) > 1e-5 or np.any(mat @ x < lo) or np.any(mat @ x > hi)
                or np.any(x < 0) or np.any(x > self.bounds) or abs(score.value(x) + r.fun) > 1e-4):
            raise RuntimeError('Integer solution failed exact recheck')
        for expr, _ in criteria:
            v = expr.value(x)
            self.limit(expr, v, v)
        return x


def solve(ref, original, mapping, subject, completed, pref):
    base = {c: t for t, row in enumerate(original) for c in row}
    pool = set(base) | {c for c, m in mapping.items() if m['direct'] in ('psych', subject)}
    prereq = {c: row['preq1'] for c, row in ref.items()}
    while True:
        extra = {prereq[c] for c in pool} - {'NONE'} - pool
        if not extra:
            break
        pool.update(extra)
    if pool - mapping.keys():
        raise ValueError(f'Unmapped courses: {pool - mapping.keys()}')
    model = Model()
    x = {}
    for t, term in enumerate(TERMS):
        for c in sorted(pool):
            if ref[c][term] != 'X' or (t < completed and base.get(c) != t):
                continue
            if t >= completed and base.get(c, 6) < completed:
                continue
            x[t, c] = model.var()

    def select(test):
        return total(v for (t, c), v in x.items() if test(t, c))

    def earlier(t, codes):
        return select(lambda u, k: u < t and k in codes)

    for t in range(6):
        model.limit(select(lambda u, c: u == t), 4, 4)
    for c in sorted(pool):
        model.limit(select(lambda t, k: k == c), upper=1)
    for (t, c), v in x.items():
        if prereq[c] != 'NONE':
            model.limit(v - earlier(t, {prereq[c]}), upper=0)
    model.limit(earlier(2, {'ACCPPDE101'}), 1, 1)
    model.limit(select(lambda t, c: c[-3] == '3'), lower=6)

    has_mid = []

    def outcome(field):
        direct = {c for c in pool if mapping[c]['direct'] == field}
        n = select(lambda t, c: c in direct)
        intermediate = select(lambda t, c: c in direct and c[-3] == '2')
        advanced = select(lambda t, c: c in direct and c[-3] == '3')
        mid = model.var()
        model.limit(mid - intermediate, upper=0)
        has_mid.append(mid)
        foundations = {c for c in direct if c[-3] in '12'} | GATES.get(field, set())
        paths = []
        for t in range(1, 6):
            path = model.var()
            model.limit(path - earlier(t, foundations), upper=0)
            model.limit(path - select(lambda u, c: u == t and c in direct and c[-3] == '3'), upper=0)
            paths.append(path)
        # One reachable tier, or zero. Maximization chooses the highest available.
        a, b, f, s = [model.var() for _ in range(4)]
        model.limit(a + b + f + s, upper=1)
        model.limit(a + b*3 + f*5 + s*7 - n, upper=0)
        model.limit(b - intermediate, upper=0)
        model.limit(f + s*2 - advanced, upper=0)
        model.limit(f + s - total(paths), upper=0)
        return (a + b*2 + f*3 + s*4, n, advanced)

    psych, new = outcome('psych'), outcome(subject)
    sizes = [4, 24, 24]
    if pref == 'equal':
        weak = [(model.minimum(p, n, size), size) for p, n, size in zip(psych, new, sizes)]
        # Absolute count imbalance = total count - 2 × smaller count, already fixed.
        goals = weak + [(psych[1] + new[1], 24), (psych[2] + new[2], 24), (psych[0] + new[0], 8)]
    else:
        pair = psych + new if pref == 'psych' else new + psych
        goals = list(zip(pair, sizes * 2))
    model.maximize(goals)

    retained = select(lambda t, c: c in base)
    still = select(lambda t, c: base.get(c) == t)
    gaps = []
    missing = []
    for (t, c), v in x.items():
        if c in PREFER_BEFORE:
            gap = model.var()
            model.limit(v - earlier(t, PREFER_BEFORE[c]) - gap, upper=0)
            gaps.append(gap)
            extra = model.var()
            model.limit(v - earlier(t+1, PREFER_BEFORE[c]) - extra, upper=0)
            missing.append(extra)
    methods = select(lambda t, c: c in {'HCBPSYC211', 'HCBPSYC313'})
    distance = total(v * abs(t - base[c]) for (t, c), v in x.items() if c in base)
    model.maximize([(retained, 24), (total(gaps)*-1, len(PREFER_BEFORE)), (total(has_mid), 2),
                    (still, 24), (total(missing)*-1, len(PREFER_BEFORE)),
                    (methods, 2), (distance*-1, 120)])

    # Resolve even exact ties without relying on HiGHS' choice of incumbent.
    bits = [x[t, c] for t, c in sorted(x, key=lambda tc: (tc[0], tc[1][-3], tc[1])) if t >= completed]
    for i in range(0, len(bits), 18):
        solution = model.maximize([(bit, 1) for bit in bits[i:i+18]])
    plan = []
    for t, row in enumerate(original):
        chosen = {c for (u, c), v in x.items() if u == t and v.value(solution)}
        rest = iter(sorted(chosen - set(row), key=lambda c: (c[-3], c)))
        plan.append([c if c in chosen else next(rest) for c in row])
    return plan


def main():
    data = inputs()
    solutions = {}
    for subject, completed, pref in itertools.product(SUBJECTS, range(1, 6), ('psych', 'equal', 'new')):
        key = f'{subject}-{completed}-{pref}'
        solutions[key] = solve(*data, subject, completed, pref)
    path = HERE / 'solutions.json'
    path.write_bytes((json.dumps(solutions, separators=(',', ':')) + '\n').encode())
    print(f'{len(solutions)} optima. SHA-256 {hashlib.sha256(path.read_bytes()).hexdigest()}')


if __name__ == '__main__':
    main()
