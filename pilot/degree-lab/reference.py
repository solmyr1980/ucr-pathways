"""Audit worker results against the workbook and a separate native SciPy MILP.

Run without arguments for the offline scenarios alone. Pass the JSON from
the browser benchmark to require all 876 comparisons. --subset checks only
the supplied inputs. The two formulations both use HiGHS, via different
runtimes. They share neither model code nor solver input.
"""
import argparse
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from copy import copy
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from cases import LEVELS, MODES, OTHERS, cases

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1] / 'degree-lab'
ORIGINAL = HERE.parent / 'degree-simulator'
spec = importlib.util.spec_from_file_location('academic', ORIGINAL / 'verify.py')
academic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(academic)
require = academic.require
REWARDS = {'primary': (110, 76, 70, 50, 45), 'secondary': (96, 65, 58), 'explore': (85,)}


def terms(plan):
    return {c: t for t, row in enumerate(plan, 1) for c in row}


def progression(plan):
    return sum((t - 4) * (int(c[-3]) - 2) for c, t in terms(plan).items())


class Evidence:
    def __init__(self):
        # Reuse the read-only workbook loader and feasibility tests of the first pilot.
        self.ref = academic.reference()
        self.mapping = academic.read_json(HERE / 'mapping.json')
        self.prep = academic.read_json(SITE / 'preparation.json')
        path = ORIGINAL / 'original.json'
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        require(digest == 'b66c46b6d5055206d7c5a0497aaa059b74a1970e39a88be872c880a635ca0bab', 'Original changed')
        self.original = academic.read_json(path)
        self.base = terms(self.original)
        academic.check_schedule(self.original, self.ref)
        data = academic.read_json(SITE / 'catalog.json')
        require(data['original'] == self.original, 'Wrong starting curriculum')
        fields = set(OTHERS) | {'PSYC'}
        require(fields == set(data['fields']) == {row['track'] for row in self.ref.values()} - {'GATE', 'PPDE'},
                'Field list changed')
        require(self.ref.keys() == self.mapping.keys() == data['courses'].keys(), 'Course index changed')
        for c, row in self.ref.items():
            role = self.mapping[c]
            require(set(role['direct'] + role['support']) <= fields and role['why'].strip(), f'{c}: evidence')
            require(row['preq1'] in self.ref or row['preq1'] == 'NONE', f'{c}: unknown prerequisite')
            expected = dict(name=row['name'].strip(), description=(row['profile'] or row['description2']).strip(),
                            preq=row['preq1'], terms=[t for t, key in enumerate(academic.TERMS, 1)
                                                     if row[key] == 'X'], **role)
            require(data['courses'][c] == expected, f'{c}: browser data mismatch')
        for c, suggested in self.prep.items():
            require(c in self.ref and suggested and set(suggested) <= self.ref.keys(), f'{c}: preparation')


class Scenario:
    def __init__(self, evidence, scenario):
        self.start = scenario.get('start',False)
        self.switch = scenario.get('changeFocus',False)
        self.resume = self.switch or 'prefix' in scenario
        self.focus = self.resume and len(scenario['priorities']) == 1
        if self.start or self.resume or 'base' in scenario:
            evidence = copy(evidence)
            prefix = scenario.get('prefix', [])
            evidence.original = scenario.get('base', prefix + [[] for _ in range(6-len(prefix))])
            evidence.base = terms(evidence.original)
            if 'base' in scenario:
                academic.check_schedule(evidence.original,evidence.ref)
        self.e = evidence
        self.cutoff = scenario['semester']
        self.priorities = scenario['priorities']
        self.mode = scenario['mode']
        require(type(self.cutoff) is int and (self.cutoff == 0 if self.start else 1 <= self.cutoff <= 5)
                and self.mode in MODES, 'Invalid settings')
        require(1 <= len(self.priorities) <= 4 and
                self.priorities.keys() <= set(OTHERS) | {'PSYC'} and
                set(self.priorities.values()) <= set(LEVELS), 'Invalid fields or priorities')
        self.eligible = {}
        for c, role in evidence.mapping.items():
            possible = self.priorities.keys() & set(role['direct'])
            if possible:
                self.eligible[c] = possible
        if self.start or self.resume:
            self.preferred = defaultdict(list)
            self.alternatives = set()
            examples = academic.read_json(SITE / 'starts.json')
            for f in self.priorities:
                for c,t in terms(examples[f]['plan']).items():
                    self.preferred[c].append(t)
                if self.resume:
                    self.alternatives.update(examples[f]['alternatives'])
            self.pool = self.preferred.keys() | self.alternatives | evidence.base.keys()
        else:
            self.pool = evidence.base.keys() | self.eligible.keys()
        self.continuation = set()
        if self.switch and self.cutoff >= 3:
            completed = terms(evidence.original[:self.cutoff])
            depth = Counter(k for c in completed for k in evidence.mapping[c]['direct'])
            for c, row in evidence.ref.items():
                if (c not in self.pool and c[-3] == '3'
                        and (row['preq1'] == 'NONE' or row['preq1'] in completed)
                        and any(depth[f] >= 2 for f in evidence.mapping[c]['direct'])
                        and any(row[t] == 'X' for t in academic.TERMS[self.cutoff:])):
                    self.continuation.add(c)
            self.pool.update(self.continuation)
        self.candidates = self.pool.copy()
        pending = list(self.pool)
        while pending:
            p = evidence.ref[pending.pop()]['preq1']
            if p != 'NONE' and p not in self.pool:
                self.pool.add(p)
                pending.append(p)

    def verify(self, result):
        """Check feasibility and recompute every objective from the chosen courses."""
        e = self.e
        plan, allocation = result['plan'], result['allocation']
        academic.check_schedule(plan, e.ref)
        academic.check_prefix(plan, e.original, self.cutoff)
        for before, after in zip(e.original, plan):
            require(all(before.index(c) == after.index(c) for c in set(before) & set(after)), 'Moved slot')
        now = terms(plan)
        require(now.keys() <= self.pool, 'Unrelated course')
        needs = {e.ref[c]['preq1'] for c in now}
        require(now.keys() - self.candidates <= needs, 'Unused gateway')
        require(allocation.keys() == now.keys() & self.eligible.keys(), 'Missing or extra allocation')
        require(all(f in self.eligible[c] for c, f in allocation.items()), 'Invalid field allocation')
        points = extra = 0
        for field, p in self.priorities.items():
            levels = [int(c[-3]) for c in now if allocation.get(c) == field]
            n = len(levels)
            points += sum(REWARDS[p][:n])
            if p == 'primary':
                points += 16 if n >= 5 and 3 in levels else 0
                extra += n if self.mode == 'deepen' else 0
            elif p == 'secondary':
                points += 12 if n >= 3 and max(levels) >= 2 else 0
        if self.focus:
            extra = len(allocation)
        common = now.keys() & e.base.keys()
        shifts = [abs(e.base[c] - now[c]) for c in common]
        gaps = sum(not any(now.get(prior, 7) < now[c] for prior in e.prep[c])
                   for c in now.keys() & e.prep.keys())
        return [points, extra, len(common), -gaps, shifts.count(0), -sum(shifts)]

    def contribution(self, c, t):
        direct = {self.priorities[f] for f in self.eligible.get(c,set())}
        points = 6 * ('primary' in direct) + 2 * ('secondary' in direct)
        points -= 70 * (t <= 2 and c[-3] == '3') + 8 * (t == 1 and c[-3] == '2')
        origins = self.preferred.get(c, [])
        if self.start:
            return points + 4 * len(origins) + 3 * (t in origins)
        points += 6 + 4 * len(origins) if origins else 5 * (c in self.alternatives)
        if c in self.continuation:
            points -= 1000
        if self.priorities.keys() & set(self.e.mapping[c]['support']):
            points += 2
        if ('COMP' in self.priorities and 'DISGATE101' not in self.e.original[0]
                and c in ('DISARIN212','DISMATH211') and t <= 3):
            points += 12
        return points

    def solve(self):
        """One binary choice per (course, semester, assigned field), including overlaps."""
        e = self.e
        objectives, constraints = [], []

        def variable(points=0, extra=0, kept=0, gap=0, still=0, distance=0):
            objectives.append((points, extra, kept, -gap, still, -distance))
            return len(objectives) - 1

        def row(positive, negative=(), lo=-np.inf, hi=0):
            constraints.append((list(positive), list(negative), lo, hi))

        chosen = {}
        by_code, by_term, field_items = defaultdict(list), defaultdict(list), defaultdict(list)
        for c in sorted(self.pool):
            for t, term in enumerate(academic.TERMS, 1):
                if e.ref[c][term] != 'X' or (t <= self.cutoff and e.base.get(c) != t):
                    continue
                for field in sorted(self.eligible.get(c, {None})):
                    primary = self.priorities.get(field) == 'primary'
                    idx = variable(extra=(self.focus and field is not None) or (primary and self.mode == 'deepen'), kept=c in e.base,
                                   still=e.base.get(c) == t, distance=abs(t-e.base.get(c, t)))
                    chosen[idx] = (c, t, field)
                    by_code[c].append(idx)
                    by_term[t].append(idx)
                    field_items[field].append(idx)

        for t in range(1, 7):
            row(by_term[t], lo=4, hi=4)
        row((i for i, (c, _, _) in chosen.items() if c[-3] == '3'), lo=6, hi=np.inf)
        row((i for i in by_code[academic.PPD] if chosen[i][1] <= 2), lo=1, hi=1)
        for c in sorted(self.pool):
            if not by_code[c]:
                continue
            row(by_code[c], hi=1)
            p = e.ref[c]['preq1']
            if p != 'NONE':
                for i in by_code[c]:
                    row([i], (j for j in by_code[p] if chosen[j][1] < chosen[i][1]))
            if c not in self.candidates:
                row(by_code[c], (j for j, (d, _, _) in chosen.items() if e.ref[d]['preq1'] == c))
            if c in e.prep:
                penalty = variable(gap=1)
                for i in by_code[c]:
                    prior = [j for d in e.prep[c] for j in by_code[d] if chosen[j][1] < chosen[i][1]]
                    row([i], [penalty, *prior])

        for f, p in sorted(self.priorities.items()):
            # Concave marginal values. A later credit can never outscore an earlier one.
            rewards = [variable(points=x) for x in REWARDS[p]]
            row(rewards, field_items[f])
            if p != 'explore':
                bonus = variable(points=16 if p == 'primary' else 12)
                for reward in rewards:
                    row([bonus], [reward])
                threshold = '3' if p == 'primary' else '2'
                row([bonus], [i for i in field_items[f] if chosen[i][0][-3] >= threshold])

        early = []
        if self.start or self.resume:
            for f in sorted(self.priorities):
                flag = variable()
                row([flag],[i for i,(c,t,_) in chosen.items() if t<=2 and f in self.eligible.get(c,set())])
                early.append(flag)
        obj = np.array(objectives, dtype=int).T
        matrix = np.zeros((len(constraints), len(objectives)), dtype=int)
        for k, (pos, neg, _, _) in enumerate(constraints):
            matrix[k, pos] = 1
            matrix[k, neg] = -1
        _, _, lower, upper = zip(*constraints)
        rules = [LinearConstraint(matrix, lower, upper)]

        # Four successive objectives. The mixed radix uses exact bounds of 24
        # retained courses and 120 semesters of aggregate displacement.
        # With four courses per term the final tie-break is equivalent to
        # progression(plan) up to a constant, regardless of subject allocation.
        tie_break = np.zeros(len(objectives), dtype=int)
        for i, (c, t, _) in chosen.items():
            tie_break[i] = (t - 4) * int(c[-3])
        stages = (obj[0], 25 * obj[1] + obj[2], (25 * obj[3] + obj[4]) * 121 + obj[5], tie_break)
        if self.start or self.resume:
            quality = 2000 * obj[3]
            if not self.switch:
                quality += 2 * tie_break
            quality[early] = 250
            for i,(c,t,_) in chosen.items():
                quality[i] += self.contribution(c, t)
            # Optimise each component separately, independent of the worker's
            # mixed-radix encoding. Retention cannot buy a weaker new curriculum.
            stages = [obj[1], obj[0]] if self.focus else [obj[0], obj[1]]
            stages.append(quality)
            if self.switch:
                stages.extend([obj[2], obj[4], obj[5], tie_break])
        for weights in stages:
            opt = milp(-weights, integrality=1, bounds=Bounds(0, 1), constraints=rules,
                       options={'mip_rel_gap': 0})
            require(opt.success and opt.mip_gap == 0, f'No certified optimum: {opt.message}')
            x = np.rint(opt.x).astype(int)
            require(np.allclose(x, opt.x, atol=1e-6, rtol=0) and np.all((x == 0) | (x == 1)),
                    'Nonbinary choice')
            require(abs(opt.fun + weights @ x) < 1e-5, 'Objective rounding')
            for rule in rules:
                value = rule.A @ x
                require(np.all(value >= rule.lb) and np.all(value <= rule.ub), 'Inconsistent assignment')
            rules.append(LinearConstraint(weights, weights @ x, weights @ x))

        selected = [(c, t, f) for i, (c, t, f) in chosen.items() if x[i]]
        plan = []
        for t, before in enumerate(e.original, 1):
            after = {c for c, u, _ in selected if t == u}
            fill = iter(sorted(after - set(before)))
            plan.append(sorted(after) if not before else [c if c in after else next(fill) for c in before])
        result = dict(plan=plan, allocation={c: f for c, _, f in selected if f})
        score = self.verify(result)
        require(score == (obj @ x).tolist(), f'Offline score {score} disagrees with returned schedule {(obj @ x).tolist()}')
        require(progression(plan) == tie_break @ x + 24, 'Offline progression mismatch')
        return score, result

    def quality(self, result):
        if not (self.start or self.resume):
            return (*self.verify(result), progression(result['plan']))
        points,extra,retained,penalty,still,distance = self.verify(result)
        score = 2000*penalty
        early = set()
        for c,t in terms(result['plan']).items():
            if t<=2: early.update(self.eligible.get(c,set()))
            score += self.contribution(c, t)
        score += 250*len(early)
        leading = (extra, points) if self.focus else (points, extra)
        if self.switch:
            return (*leading, score, retained, still, distance, progression(result['plan']))
        return (*leading, score + 2*progression(result['plan']))


def key(request):
    return json.dumps(request, sort_keys=True, separators=(',', ':'))


def run(rows, browser):
    evidence = Evidence()
    fixtures = {'original': academic.fixture('original', evidence.original)}
    distinct, exact, groups = set(), 0, Counter()
    paired, timings = defaultdict(dict), defaultdict(dict)
    gaps, overlaps, gateways = Counter(), 0, 0
    for index, row in enumerate(rows, 1):
        request = row['input']
        try:
            scenario = Scenario(evidence, request)
            optimum, reference = scenario.solve()
            result = row['result'] if browser else reference
            if browser:
                require(result.get('status') == 'optimal', 'No browser optimum')
                score = scenario.verify(result)
                require(all(type(s) is int for s in result['score']) and score == result['score'],
                        f'Browser score mismatch. Recomputed {score}, received {result["score"]}')
                require(score == optimum, f'Browser {score}, offline optimum {optimum}')
                require(progression(result['plan']) == progression(reference['plan']),
                        'Browser progression tie-break is suboptimal')
            plan = result['plan']
            exact += terms(plan) == terms(reference['plan'])
            distinct.add(tuple(tuple(sorted(t)) for t in plan))
            label = f'case-{index:04}'
            fixtures[label] = academic.fixture(label, plan)
            groups[len(request['priorities'])-1] += 1
            counted = result['allocation']
            gaps[-optimum[3]] += 1
            overlaps += any(len(evidence.mapping[c]['direct'] & scenario.priorities.keys()) > 1 for c in counted)
            gateways += bool(terms(plan).keys() - counted.keys() - evidence.base.keys())
            n = sum(scenario.priorities[f] == 'primary' for f in counted.values())
            score = [*optimum, progression(plan)]
            paired[key([scenario.cutoff, scenario.priorities])][scenario.mode] = (score, terms(plan), n)
            timings[key([scenario.mode, scenario.priorities])][scenario.cutoff] = score
        except Exception as error:
            raise ValueError(f'Case {index}: {request} — {error}') from error

    test = academic.validator(fixtures)
    require(test.returncode == 0 and test.stdout.startswith(f'{len(fixtures)} canonical records pass'),
            test.stdout + test.stderr)
    print(test.stdout.strip())
    for fixture in fixtures.values():
        fixture['programmes'][0]['schedule']['semesters'][0]['courses'][0]['credits'] = 0
    negative = academic.validator(fixtures)
    require(negative.returncode != 0 and all(f'{name}.json:' in negative.stderr for name in fixtures),
            'Shared validator missed a labelled credit mutation')
    print(f'{len(fixtures)} credit mutations rejected including the original.')
    print(f'Additional field counts: {dict(sorted(groups.items()))}. Distinct semester assignments: {len(distinct)}.')
    print(f'{overlaps} cases with shared eligibility. {gateways} with uncredited new prerequisites. '
          f'Cases by number of advisory gaps: {dict(sorted(gaps.items()))}.')
    if browser:
        print(f'{len(rows)} browser objectives match all six independent optimum components '
              f'and the progression tie-break. {exact} also match course and semester choices.')
    pairs = [p for p in paired.values() if len(p) == 2]
    for pair in pairs:
        keep, deepen = pair['keep'][0], pair['deepen'][0]
        require(keep[0] == deepen[0] and keep[2:] >= deepen[2:] and pair['keep'][2] <= pair['deepen'][2],
                'Policy comparison contradicts objective')
        if pair['keep'][2] == pair['deepen'][2]:
            require(keep[2:] == deepen[2:], 'Unequal objectives at identical primary counts')
    print(f'{len(pairs)} settings compared in both modes. '
          f'{sum(p["keep"][1] != p["deepen"][1] for p in pairs)} schedules changed. '
          f'{sum(p["keep"][2] < p["deepen"][2] for p in pairs)} gained primary courses. '
          f'{sum(p["keep"][0][2] > p["deepen"][0][2] for p in pairs)} retained fewer originals in deepen mode.')
    # Freezing more of the original curriculum can only narrow the feasible set.
    comparisons = 0
    for by_term in timings.values():
        scores = [by_term[t] for t in sorted(by_term)]
        for earlier, later in zip(scores, scores[1:]):
            require(earlier >= later, 'Later cutoff improved the optimum')
            comparisons += 1
    print(f'{comparisons} timing comparisons. No later cutoff improved the objective.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('browser', type=Path, nargs='?', help='JSON array of {input,result} from browser')
    parser.add_argument('--subset', action='store_true', help='allow input sets other than the full benchmark')
    args = parser.parse_args()
    suite = cases()
    rows = academic.read_json(args.browser) if args.browser else [{'input': x} for x in suite]
    require(isinstance(rows, list) and rows, 'Expected one or more browser results')
    if not args.subset:
        require(Counter(key(r['input']) for r in rows) == Counter(map(key, suite)),
                'Browser output must cover every benchmark scenario exactly once')
    run(rows, bool(args.browser))
