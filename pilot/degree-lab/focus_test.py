"""Audit depth, complement selection and preservation with independent optima."""
import argparse
from collections import Counter

from playwright.sync_api import sync_playwright

from benchmark import HARNESS, START, measured, serve
from reference import Evidence, SITE, Scenario, academic, require, terms


def audit(page):
    evidence = Evidence()
    starts = academic.read_json(SITE / 'starts.json')
    openings = academic.read_json(SITE / 'explore.json')
    fixtures, times, kinds, comparisons = {}, [], Counter(), []

    def compare(kind, request):
        row = page.evaluate('input=>runCase(input)', request)
        times.append(row['ms'])
        if row['ms'] >= 500:
            print('Timing over 500 ms', kind, request['semester'], list(request['priorities']), row['ms'])
        answer = row['result']
        model = Scenario(evidence, request)
        require(answer['score'] == model.verify(answer), f'{kind} reported score')
        comparisons.append((model, answer, kind, request))
        continuation = model.continuation.intersection(terms(answer['plan']))
        require(continuation == set(answer.get('continuation', [])), f'{kind} unlabelled continuation')
        label = f'objective-{len(fixtures)}'
        fixtures[label] = academic.fixture(label, answer['plan'])
        kinds[kind] += 1
        return answer

    def redirect(kind, previous, n, field):
        return compare(kind, dict(base=previous, semester=n, changeFocus=True,
                                  mode='keep', priorities={field: 'primary'}))

    for f, source in starts.items():
        unchanged = redirect('same field', source['plan'], 2, f)
        require(unchanged['plan'] == source['plan'], f'Arbitrary reshuffle in {f}')

    psych = starts['PSYC']['plan']
    require(evidence.original != psych and terms(psych)['GOSPHIL214'] == 2, 'Missing discovery')
    additive = compare('add', dict(base=psych, semester=2, mode='keep',
                                   priorities={'PSYC': 'primary', 'PHIL': 'primary'}))
    require(Counter(additive['allocation'].values()) == {'PSYC': 9, 'PHIL': 5}, 'Additive example')
    philosophy = redirect('switch', psych, 2, 'PHIL')
    require(len(philosophy['allocation']) == 7 and 'GOSPHIL214' in philosophy['allocation'],
            'Philosophy depth or cited encounter')
    require({'GOSGATE102', 'GOSLAWJ213', 'DISARIN111', 'HCBCOGN311'} <= terms(philosophy['plan']).keys(),
            'Missing legal, ethical and cognitive complements')
    require('BENLEAD211' not in terms(philosophy['plan']), 'Applied leadership has displaced new content')
    law = redirect('second decision', philosophy['plan'], 3, 'LAWJ')
    require(terms(law['plan'])['GOSGATE102'] == 3, 'Lost adopted gateway')
    for n in range(1, 6):
        redirect('unrelated field', psych, n, 'COMP')
    late = redirect('late decision', psych, 5, 'ECON')
    require(set(late['allocation']) == {'BENECON212', 'BENECON312'}, 'Late Economics opportunities')

    # Early versions lost a feasible direct course when advanced courses
    # clustered in the wrong term. Test those nine cases explicitly.
    for source, n, target, maximum in (
        ('DATA',3,'BUSI',7), ('ECOL',3,'BUSI',7), ('PHIL',3,'BUSI',7),
        ('ECOL',4,'MATH',2), ('HIST',4,'COMP',2), ('HIST',4,'MATH',2),
        ('PHIL',3,'ECOL',7), ('PHIL',4,'MATH',2), ('SOCI',4,'DATA',4),
    ):
        result = redirect('late capacity', starts[source]['plan'], n, target)
        require(len(result['allocation']) == maximum, f'Lost attainable depth in {source} to {target}')

    for mode in ('keep', 'deepen'):
        both = compare('combine', dict(start=True, semester=0, mode=mode,
                                       priorities={'COMP': 'primary', 'MEDI': 'primary'}))
        require(Counter(both['allocation'].values()) == {'COMP': 7, 'MEDI': 7}, 'Shared totals')
        if mode == 'keep':
            other = terms(both['plan']).keys() - both['allocation'].keys()
            require(len(other) == 10 and {'DISGATE102', 'DISARIN311', 'MCCLITR111',
                                          'MCCHEAM111', 'MCCCOMM312'} <= other, 'Missing complements')

    preparation = {'DISGATE101', 'DISGATE102', 'DISMATH211', 'DISARIN212'}
    for opening in openings:
        for n in (1, 2):
            prefix = opening['plan'][:n]
            request = dict(prefix=prefix, semester=n, mode='keep')
            comp = compare('computing', dict(request, priorities={'COMP': 'primary'}))
            schedule = terms(comp['plan'])
            if 'DISGATE101' not in prefix[0]:
                require(comp['score'][3] == -1 and schedule['DISCOMP311'] > schedule['DISCOMP312'] == 4,
                        'Missing or unexplained algorithms warning')
                require(all(schedule[c] < 4 for c in preparation), 'Weak preparation for advanced algorithms')
            priorities = dict(ARIN='primary', DATA='primary', COMP='secondary', MEDI='explore')
            for mode in ('keep', 'deepen'):
                result = compare('four after exploration', dict(request, mode=mode, priorities=priorities))
                require(set(result['allocation'].values()) == priorities.keys(), 'Unrepresented subject')
                if mode == 'deepen':
                    compare('four after switch', dict(base=result['plan'], semester=n+1, changeFocus=True,
                            mode='keep', priorities=dict(PSYC='primary', LEAD='secondary',
                                                         PHIL='primary', POLI='explore')))
    rejected = dict(prefix=openings[0]['plan'][:1], semester=1, mode='keep',
                    priorities=dict.fromkeys(('ARIN','DATA','COMP','MEDI','LEAD'), 'primary'))
    page.evaluate('input=>runCase(input,true)', rejected)
    # Run the native optimisation separately from the worker timings.
    print('Browser worker timings', measured(times, 500))
    for model, answer, kind, request in comparisons:
        _, independent = model.solve()
        require(model.quality(answer) == model.quality(independent), f'{kind} objective for {request}')
    checked = academic.validator(fixtures)
    require(checked.returncode == 0 and checked.stdout.startswith(f'{len(fixtures)} canonical records pass'),
            checked.stdout + checked.stderr)
    print(checked.stdout.strip())
    print('Independent objectives matched', dict(kinds))
    print('Change of focus', philosophy['score'], 'added interest', additive['score'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    args = parser.parse_args()
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page()
        page.goto(url + HARNESS)
        page.evaluate(START)
        page.context.set_offline(True)
        audit(page)
        browser.close()
