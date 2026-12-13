"""Cross-check shipped curricula against the workbook, independently of the JS solver.

Run alongside test_starts.py and the historical benchmark. Includes the 25 focus
ceilings, repeated decisions, both exploration prefixes and all Zeeland choices.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import nullcontext
from statistics import median

from playwright.sync_api import sync_playwright
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from benchmark import CALIBRATE, HARNESS, START, calibration, measured, serve, throttle
from reference import Evidence, SITE, academic, require, terms


class Depth:
    """Formal maximum with any 151-course completion, ignoring editorial preferences."""
    def __init__(self, evidence):
        self.slots = [(c, t) for c, course in evidence.ref.items()
                      for t, key in enumerate(academic.TERMS, 1) if course[key] == 'X']
        courses, semesters = defaultdict(list), defaultdict(list)
        for i, (c, t) in enumerate(self.slots):
            courses[c].append(i)
            semesters[t].append(i)
        rows = [(0, indices, 1, []) for indices in courses.values()]
        rows += [(4, semesters[t], 4, []) for t in range(1, 7)]
        rows += [(6, [i for i, (c, _) in enumerate(self.slots) if c[-3] == '3'], 24, []),
                 (1, [i for i in courses[academic.PPD] if self.slots[i][1] <= 2], 1, [])]
        for i, (c, t) in enumerate(self.slots):
            p = evidence.ref[c]['preq1']
            if p != 'NONE':
                rows.append((-1, [i], 0, [j for j in courses[p] if self.slots[j][1] < t]))
        matrix = lil_matrix((len(rows), len(self.slots)))
        for r, (_, positive, _, negative) in enumerate(rows):
            matrix[r, positive] = 1
            if negative:
                matrix[r, negative] = -1
        self.rules = LinearConstraint(matrix.tocsc(), [r[0] for r in rows], [r[2] for r in rows])
        self.fields = {field: {c for c, m in evidence.mapping.items() if field in m['direct']}
                       for field in academic.read_json(SITE / 'starts.json')}
        self.ref = evidence.ref

    def maximum(self, field, prefix, attained):
        eligible = self.fields[field]
        if attained == len(eligible):
            return attained  # A validated plan attaining the catalogue bound is a certificate.
        locked = terms(prefix)
        lower = [int(locked.get(c) == t) for c, t in self.slots]
        optimum = milp([-int(c in eligible) for c, _ in self.slots], integrality=1,
                       bounds=Bounds(lower, 1), constraints=self.rules, options={'mip_rel_gap': 0})
        require(optimum.success and optimum.mip_gap == 0, 'Uncertified formal maximum')
        witness = [[c for x, (c, s) in zip(optimum.x, self.slots) if x > .5 and s == t]
                   for t in range(1, 7)]
        require(all(set(a) == set(b) for a, b in zip(prefix, witness)), 'Prefix not fixed')
        witness[:len(prefix)] = prefix
        academic.check_schedule(witness, self.ref)
        count = len(terms(witness).keys() & eligible)
        require(abs(count + optimum.fun) < 1e-6 and count >= attained, 'Incorrect upper bound')
        return count


class Audit:
    def __init__(self, page):
        self.e = Evidence()
        self.depth = Depth(self.e)
        self.starts = academic.read_json(SITE / 'starts.json')
        require(len(self.starts) == 25, 'Expected 25 subjects')
        self.page = page
        self.fixtures = {}
        self.times = defaultdict(list)
        self.total, self.warnings, self.distinct = Counter(), Counter(), set()
        self.continuations = Counter()
        self.gaps = defaultdict(Counter)

    def schedule(self, kind, plan):
        academic.check_schedule(plan, self.e.ref)
        label = f'case-{len(self.fixtures)}'
        self.fixtures[label] = academic.fixture(label, plan)
        self.total[kind] += 1
        self.distinct.add(tuple(tuple(sorted(row)) for row in plan))
        now = terms(plan)
        gaps = [c for c, t in now.items() if c in self.e.prep and all(
            now.get(p, 7) >= t for p in self.e.prep[c])]
        if gaps:
            self.warnings[kind] += 1
            self.gaps[kind].update(gaps)

    def run(self, kind, req):
        row = self.page.evaluate('input=>runCase(input)', req)
        self.times[kind].append(row['ms'])
        answer = row['result']
        plan, credit = answer['plan'], answer['allocation']
        self.schedule(kind, plan)
        fields = req['priorities'].keys()
        possible = {c: fields & set(self.e.mapping[c]['direct']) for c in terms(plan)}
        require(credit.keys() == {c for c, eligible in possible.items() if eligible}
                and all(f in possible[c] for c, f in credit.items()), f'Allocation error in {req}')
        before = req.get('prefix', req.get('base', self.e.original))
        if not req.get('start'):
            academic.check_prefix(plan, before, req['semester'])
            require(all(old.index(c) == new.index(c) for old, new in zip(before, plan)
                        for c in set(old) & set(new)), 'Same-term course changed slot')
        if req.get('changeFocus'):
            done = terms(before[:req['semester']])
            exposure = Counter(f for c in done for f in self.e.mapping[c]['direct'])
            for c in answer['continuation']:
                require(req['semester'] >= 3 and c[-3] == '3' and c in terms(plan) and c not in terms(before)
                        and any(exposure[f] >= 2 for f in self.e.mapping[c]['direct'])
                        and self.e.ref[c]['preq1'] in {'NONE', *done}, f'Unprepared continuation {c}')
            if answer['continuation']:
                self.continuations[kind] += 1
        return answer

    def focus(self):
        for f, seed in self.starts.items():
            answer = self.run('focus', dict(start=True, semester=0, mode='keep', priorities={f: 'primary'}))
            count = len(answer['allocation'])
            ceiling = self.depth.maximum(f, [], count)
            require(seed['plan'] == answer['plan'] and (seed['available'], seed['feasible'], seed['selected'])
                    == (len(self.depth.fields[f]), ceiling, count), f'Counts disagree for {f}')
            if ceiling > count:
                require(f in ('DELT', 'SUST') and ceiling == count + 1 and
                        self.depth.fields[f] - terms(answer['plan']).keys() == {'ENSSUST313'},
                        f'Unexplained gap for {f}')
        psych = self.starts['PSYC']
        require(psych['selected'] == 9 and 'GOSPHIL214' in terms(psych['plan'][:2]), 'Psychology start')
        joint = self.run('combine', dict(start=True, semester=0, mode='keep',
                                         priorities={'COMP': 'primary', 'MEDI': 'primary'}))
        require(Counter(joint['allocation'].values()) == {'COMP': 7, 'MEDI': 7}, 'Joint start')

    def switch(self, initial='PSYC'):
        before = self.starts[initial]['plan']
        for n in range(1, 6):
            for f in self.starts:
                if f == initial:
                    continue
                request = dict(base=before, semester=n, changeFocus=True, mode='keep', priorities={f: 'primary'})
                answer = self.run('switch', request)
                count = len(answer['allocation'])
                maximum = self.depth.maximum(f, before[:n], count)
                require(count == maximum, f'Check {initial} to {f} after {n}: {count} vs {maximum}')
                if n == 2 and initial == 'PSYC':
                    self.run('second decision', dict(base=answer['plan'], semester=3, changeFocus=True,
                                                     mode='keep', priorities={'PSYC': 'primary'}))

    def explore(self):
        openings = academic.read_json(SITE / 'explore.json')
        require(len(openings) == len({tuple(s['plan'][0]) for s in openings}) == 10, 'Explore openings')
        for opening in openings:
            for n in (1, 2):
                prefix = opening['plan'][:n]
                request = dict(prefix=prefix, semester=n, mode='keep')
                losses = set()
                for f, seed in self.starts.items():
                    result = self.run(f'explore {n}', dict(request, priorities={f: 'primary'}))
                    count = len(result['allocation'])
                    maximum = self.depth.maximum(f, prefix, count)
                    require(count == maximum, f'{opening["title"]}, {n}, {f}: {count} vs {maximum}')
                    if count < seed['selected']:
                        losses.add(f)
                require(losses == opening['loss'][n-1].keys(), f'Loss text mismatch in {opening["title"]}')
                for mode in ('keep', 'deepen'):
                    self.run('joint follow-up', dict(request, mode=mode, priorities=dict(
                        COMP='primary', ARIN='secondary', DATA='primary', MEDI='explore')))
        # Invalid prefixes must fail without poisoning the next request.
        prefix = openings[0]['plan'][:1]
        bad = [[prefix[0][0]] * 4]
        self.page.evaluate('input=>runCase(input,true)', dict(prefix=bad, semester=1, mode='keep',
                                                             priorities={'PSYC': 'primary'}))
        self.run('recovery', dict(prefix=prefix, semester=1, mode='keep', priorities={'PSYC': 'primary'}))

    def zeeland(self):
        data = academic.read_json(SITE / 'zeeland.json')
        plans = data['plans']
        require(len(plans) == 128 and 'terms' in plans[-1], 'Missing Zeeland choices')
        for mask, item in enumerate(plans):
            if 'terms' not in item:
                require(item['reason'] and item['fixes'] and all(0 <= k < len(plans) and
                        'terms' in plans[k] and (k & mask) == mask for k in item['fixes']),
                        f'Incorrect or infeasible adjustment for {mask}')
                continue
            plan = item['terms']
            self.schedule('zeeland', plan)
            require(terms(plan).keys() <= data['courses'].keys(), f'Unreviewed course in {mask}')
            aims = {g['key'] for g in data['groups'] if not g['bit'] or g['bit'] & mask}
            supplied = {data['courses'][c]['group'] for c in terms(plan) if c != academic.PPD
                        and not (c == 'BENGATE102' and 'math' not in aims)}
            require(aims == supplied, f'Check groups for mask {mask}: {aims ^ supplied}')

    def historical(self):
        self.schedule('historical', self.e.original)
        require(len(self.depth.fields['PSYC'] & terms(self.e.original).keys()) == 7, 'Fixture changed')
        cases = academic.read_json(SITE / 'device.json')
        require(len(cases) == 12, 'Missing device probes')
        for case in cases:
            answer = self.run('device', case['input'])
            require(answer['score'] == case['expected'], 'On-device score disagreement')

    def finish(self, limit=500):
        test = academic.validator(self.fixtures)
        require(test.returncode == 0 and test.stdout.startswith(f'{len(self.fixtures)} canonical records pass'),
                test.stdout + test.stderr)
        print(test.stdout.strip(), len(self.distinct), 'distinct semester assignments.')
        print('Plans with additional advanced study in a previous subject', dict(self.continuations))
        for kind, n in self.total.items():
            print(kind, n, 'plans,', self.warnings[kind], 'with advisory gaps.',
                  measured(self.times[kind], limit) if kind in self.times else '')
            if self.gaps[kind]:
                print('Advisory courses', self.gaps[kind].most_common())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    parser.add_argument('--all-switches', action='store_true', help='Test all 3,000 single-start switches')
    parser.add_argument('--phone', action='store_true', help='Throttle the Linux test renderer')
    args = parser.parse_args()
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport=dict(width=390, height=844) if args.phone else dict(width=1440, height=960),
                                has_touch=args.phone, is_mobile=args.phone, device_scale_factor=2 if args.phone else 1)
        page.goto(url + HARNESS)
        with throttle(browser) if args.phone else nullcontext():
            page.evaluate(START)
            page.context.set_offline(True)
            audit = Audit(page)
            audit.focus()
            for field in audit.starts if args.all_switches else ['PSYC']:
                audit.switch(field)
            audit.explore()
            audit.zeeland()
            audit.historical()
            if args.phone:
                worker, = page.workers
                slow = median(worker.evaluate(CALIBRATE)[1:])
        if args.phone:
            print('Worker calibration', calibration(worker, slow))
        audit.finish(2000 if args.phone else 500)
        browser.close()
