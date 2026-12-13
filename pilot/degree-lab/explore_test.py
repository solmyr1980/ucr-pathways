"""Check the slide opening, timing explanations and actual student choices."""
import argparse
from collections import Counter
from playwright.sync_api import sync_playwright
from benchmark import HARNESS, START, serve
from explore import SITE, SLIDES, academic, earliest, generate
from validation import Audit, terms

read = academic.read_json


def validate_openings(rows, mapping, groups, ref):
    first = read(SLIDES)['find']['semesters'][0]['courses']
    assert rows[0]['plan'][0] == [c['code'] for c in first]
    assert len(rows) == len({tuple(row['plan'][0]) for row in rows}) == 10
    cluster = {f: name for name, keys in groups.items() for f in keys}
    introductory, direct = set(), set()
    for row in rows:
        fall, spring = row['plan']
        assert all(c[-3] == '1' for c in fall) and fall[0] == academic.PPD
        assert len({cluster[f] for f in row['fields'][0]}) == 3
        introductory.update(cluster[f] for f in row['fields'][0])
        for sem, featured in zip((fall[1:], spring), row['fields'], strict=True):
            for code, field in zip(sem, featured, strict=True):
                eligible = mapping[code]['direct']
                assert field in eligible if eligible else field is None
                direct.update(eligible)
    assert direct == set(cluster) and introductory == set(groups)

    # In the broadest opening, substitute another accessible introduction for
    # each spring course in turn. Which later courses become unreachable?
    fall, spring = rows[1]['plan']
    blocked = {'BENGATE102': {'BENECON311', 'BENLEAD312'},
               'DISGATE102': {'DISDATA312', 'DISMATH312'},
               'ENSGATE201': {'ENSSUST315'}, 'HCBCOGN312': {'HCBCOGN312'}}
    for j, code in enumerate(spring):
        alternative = [fall, spring.copy()]
        alternative[1][j] = 'MCCLITR112'
        assert ref['MCCLITR112']['2027h1'] == 'X' and ref['MCCLITR112']['preq1'] == 'NONE'
        assert earliest(ref, [fall, spring]).keys() - earliest(ref, alternative).keys() == blocked[code]


def audit(page):
    test = Audit(page)
    rows = read(SITE/'explore.json')
    assert rows == generate()
    validate_openings(rows, test.e.mapping, read(SITE/'catalog.json')['groups'], test.e.ref)
    immediate = {}
    for f, source in test.starts.items():
        first = test.run('start', dict(start=True, semester=0, priorities={f:'primary'}, mode='keep'))
        assert first['plan'] == source['plan']
        immediate[f] = len(first['allocation'])
        assert immediate[f] == source['selected']

    for n in (1, 2):
        losses, gaps, early_advanced = Counter(), Counter(), Counter()
        for i, row in enumerate(rows, 1):
            prefix = row['plan'][:n]
            reachable = earliest(test.e.ref, prefix)
            missed = set()
            request = dict(prefix=prefix, semester=n, mode='keep')
            for f, eligible in test.depth.fields.items():
                answer = test.run(f'focus after {n}', dict(request, priorities={f:'primary'}))
                actual = set(answer['allocation'])
                # Ignoring other courses can only increase reachability. If the
                # worker fits that entire upper bound in a legal 24-course degree,
                # this proves maximum depth in this field with this prefix.
                possible = eligible & reachable.keys()
                assert actual == possible, (i, n, f, sorted(possible - actual))
                if len(actual) < immediate[f]:
                    assert len(actual) + 1 == immediate[f]
                    losses[f] += 1
                    missed.add(f)
                taken = terms(answer['plan'])
                for c, t in taken.items():
                    if t <= 2 and c[-3] == '3':
                        early_advanced[c] += 1
                    if c in test.e.prep and all(taken.get(k, 7) >= t for k in test.e.prep[c]):
                        gaps[f, c] += 1
                        if c == 'DISCOMP312' and f == 'COMP':
                            assert taken['DISARIN212'] < t and taken['DISMATH211'] < t
                if i == 1 and f == 'PSYC':
                    print('Slide opening to psychology', n, len(actual), answer['plan'])
                    assert len(actual) == 9
            assert missed == row['loss'][n-1].keys(), (n, i, missed, row['loss'][n-1])

            # Follow three early interests together. Then give priority to a
            # fourth field outside the opening and switch again a semester on.
            early = row['fields'][0]
            exposed = {f for c in terms(prefix) for f in test.e.mapping[c]['direct']}
            outside = sorted(test.starts.keys() - exposed)
            other = outside[i % len(outside)]
            combined = test.run('three', dict(request, priorities=dict.fromkeys(early, 'primary')))
            assert set(combined['allocation'].values()) == set(early)
            priorities = dict(zip([*early, other], ['primary','secondary','explore','primary']))
            four = test.run('four', dict(request, mode='deepen', priorities=priorities))
            assert other in four['allocation'].values()
            test.run('later switch', dict(base=four['plan'], semester=n+1, mode='keep',
                                          changeFocus=True, priorities={other:'primary'}))
        print(f'After {n} semesters (250 cases), below Focus by field', losses)
        print('Advisory gaps', gaps, 'First-year advanced courses', early_advanced)
    rejected = dict(prefix=[rows[0]['plan'][0][::-1], rows[0]['plan'][0]],
                    semester=2, mode='keep', priorities={'PSYC':'primary'})
    page.evaluate('input=>runCase(input,true)', rejected)
    test.finish()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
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
