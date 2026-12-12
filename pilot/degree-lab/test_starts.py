"""Verify independent workbook legality and field counts in the real browser worker."""
import argparse
from itertools import combinations
import json
from statistics import median
from playwright.sync_api import sync_playwright
from benchmark import ROOT, serve, HARNESS, START
from reference import academic, Scenario, Evidence

def check(req, answer, fixtures):
    p, a = answer['plan'], answer['allocation']
    academic.check_schedule(p, ref)
    fields = req['priorities'].keys()
    assert set(a) <= set(sum(p,[]))
    for c in sum(p,[]):
        eligible = set(mapping[c]['direct']) & fields
        assert (a[c] in eligible) if eligible else (c not in a)
    if req.get('start'):
        allowed = {c for f in fields for c in sum(seeds[f]['plan'],[])}
        assert set(sum(p,[])) <= allowed
        if len(fields) == 1:
            assert p == seeds[next(iter(fields))]['plan']
        assert set(a.values()) == fields
    else:
        academic.check_prefix(p,req['base'],req['semester'])
        assert answer['score'][2] == len(set(sum(p,[])) & set(sum(req['base'],[])))
    fixtures['plan'+str(len(fixtures))] = academic.fixture('schedule',p)

def run(page):
    fixtures, times, late, gaps = {}, [], [], []
    evidence = Evidence()
    comparisons = []
    def solve(req):
        r = page.evaluate('input=>runCase(input)', req)
        times.append(r['ms'])
        check(req,r['result'],fixtures)
        if not req.get('start') or len(req['priorities']) > 1:
            model = Scenario(evidence,req)
            _, offline = model.solve()
            assert model.verify(r['result']) == r['result']['score']
            assert model.quality(r['result']) == model.quality(offline), req
            comparisons.append(bool(req.get('start')))
        return r['result']
    keys = sorted(seeds)
    groups = [(k,) for k in keys] + list(combinations(keys,2))
    for n in (3,4):
        groups += [tuple(keys[(i+j*7)%25] for j in range(n)) for i in range(25)]
    for i,group in enumerate(groups):
        req = dict(start=True,semester=0,mode='keep',priorities=dict.fromkeys(group,'primary'))
        r = solve(req)
        early = {f for c in sum(r['plan'][:2],[]) for f in mapping[c]['direct']}
        if not early.issuperset(group): late.append((group,set(group)-early))
        if r['score'][3]: gaps.append(group); print('Suggested preparation to review',group,r['plan'])
        if i%10 == 0:
            reverse = dict(req, priorities=dict.fromkeys(group[::-1],'primary'))
            assert solve(reverse) == r
        if len(group) != 2:
            if len(group)>1:
                req['priorities'][group[-1]] = 'explore'
                req['priorities'][group[1]] = 'secondary'
                r = solve(req)
            added = next(k for k in keys[i%25:]+keys if k not in group)
            for t in (range(1,6) if len(group)==1 else [i%5+1]):
                change = dict(semester=t,base=r['plan'],mode='keep' if t%2 else 'deepen',
                              priorities={group[0]:'secondary',added:'primary'})
                new = solve(change)
                if t<5:
                    solve(dict(change,base=new['plan'],semester=t+1,priorities={added:'primary'}))
    bad = dict(base=seeds['ECON']['plan'][::-1],semester=1,mode='keep',priorities={'ARIN':'primary'})
    for req in [bad, dict(bad,start=True,semester=0),dict(bad,base=None,priorities={})]:
        page.evaluate('input=>runCase(input,true)', req)
    test = academic.validator(fixtures)
    assert test.returncode==0 and test.stdout.startswith(f'{len(fixtures)} canonical records pass'),test.stderr
    print(test.stdout.strip(), len(groups),'starting sets',len(late),'with later study',len(gaps),'with advisory gaps')
    print('Independent objectives matched',sum(comparisons),'joint starts and',comparisons.count(False),'revisions')
    print('Median, max and >=500 ms',median(times),max(times),sum(t>=500 for t in times))
    if late: print(late[:5])

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--chromium')
    args = parser.parse_args()
    seeds = json.loads((ROOT/'degree-lab/starts.json').read_text())
    mapping = json.loads((ROOT/'pilot/degree-lab/mapping.json').read_text())
    ref = academic.reference()
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page()
        page.goto(url+HARNESS)
        page.evaluate(START)
        page.context.set_offline(True)
        run(page)
        browser.close()
