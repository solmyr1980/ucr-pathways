"""Audit the shipped Zeeland JSON, including all omissions and failed selections."""
from collections import Counter

from zeeland import OUT, SLIDES, academic, deck, require, terms
from zeeland_pool import POOL


def validate():
    data = academic.read_json(OUT)
    course_info, plans, groups = data['courses'], data['plans'], data['groups']
    question, original = deck()
    ref = academic.reference()
    prep = academic.read_json(OUT.parent / 'preparation.json')
    require(question == data['question'] and plans[127]['terms'] == original, 'Changed slide curriculum')
    require([g['bit'] for g in groups] == [0, 1, 2, 4, 8, 16, 32, 64]
            and [g['step'] for g in groups] == [1, 2, 3, 4, 5, 5, 6, 6]
            and len({g['color'] for g in groups}) == 8 and len(data['steps']) == 6,
            'Check independent toggles, colours and reveals')
    require(len(plans) == 128 and course_info.keys() == POOL.keys(), 'Unexpected selection table')
    for c, item in course_info.items():
        require(item == {k: POOL[c][k] for k in ('group', 'role', 'why')} and item['why'].strip(),
                f'Incomplete review for {c}')
    stage = {g['key']: g['step'] for g in groups} | {'core': 6}
    counts = [sum(stage[course_info[c]['group']] <= step for c in terms(original)) for step in range(7)]
    require(counts == [0, 6, 11, 15, 18, 21, 24], f'Unexpected reveal {counts}')
    slide_rows = academic.read_json(SLIDES / 'schedules.json')['programmes'][3]['schedule']['semesters']
    for row in slide_rows:
        for c in row['courses']:
            require(c['credits'] == 7.5 and c['level'] == int(c['code'][-3])
                    and c['name'] == ref[c['code']]['name'].strip(), f'Review slide entry {c["code"]}')

    valid = {i for i, item in enumerate(plans) if 'terms' in item}
    records, curricula, failures, gaps = {}, {}, Counter(), []
    fixes = 0
    for mask, item in enumerate(plans):
        groups_on = {g['key'] for g in groups if g['bit'] & mask or not g['bit']} | {'core'}
        # Derive the permitted candidates independently of the placement optimizer.
        possible = {c for c, role in course_info.items() if role['group'] in groups_on}
        if mask != 127:
            possible -= {'BENECON211', 'GOSPHIL313'}
        if not mask & 4:
            possible.discard('GOSPOLI111')
        if not mask & 2:
            possible.discard('BENECON312')
        for c in list(possible):
            need = ref[c]['preq1']
            if need != 'NONE':
                possible.add(need)
        if mask not in valid:
            # Even without timing of prerequisites or preparation, these upper bounds
            # prove that a complete degree is impossible from this reviewed pool.
            advanced = sum(c[-3] == '3' for c in possible)
            fall = sum(any(ref[c][term] == 'X' for term in ('2026h2', '2027h2', '2028h2')) for c in possible)
            if len(possible) < 24:
                kind, evidence = 'courses', f'{len(possible)} of 24'
            elif advanced < 6:
                kind, evidence = 'advanced', f'{advanced} relevant 300-level'
            else:
                require(fall < 12, f'No independent reason for failure {mask}')
                kind, evidence = 'autumn', f'{fall} of the courses that fit your choices run in autumn'
            require(evidence in item['reason'] and set(item) == {'reason', 'fixes'}, f'Wrong feedback {mask}')
            failures[kind] += 1
            minimal = min(i.bit_count() for i in valid if mask & i == mask)
            require(1 <= len(set(item['fixes'])) == len(item['fixes']) <= 3, f'Missing recovery {mask}')
            for fix in item['fixes']:
                require(fix in valid and fix & mask == mask and fix.bit_count() == minimal,
                        f'Invalid or excessive addition {mask} to {fix}')
                fixes += 1
            continue

        plan = item['terms']
        academic.check_schedule(plan, ref)
        when = terms(plan)
        codes = curricula[mask] = frozenset(when)
        require(codes <= possible, f'Unreviewed or omitted course {mask}: {codes-possible}')
        require({c for c in terms(original) if course_info[c]['group'] == 'env'} <= codes,
                f'Missing environmental foundation {mask}')
        require({course_info[c]['group'] for c in codes if c != 'BENGATE102'} == groups_on,
                f'Missing or unwanted perspective {mask}')
        if not mask & 2:
            require(('BENGATE102' in codes) == bool(mask & 1), f'Unexplained overlap {mask}')
            if 'BENGATE102' in codes:
                require('BENECON311' in codes and ref['BENECON311']['preq1'] == 'BENGATE102',
                        f'No need for statistical prerequisite {mask}')
        for c, t in when.items():
            require(not (t == 1 and c[-3] == '2' or t <= 2 and c[-3] == '3'), f'Check early {c}/{mask}')
            if c in prep and not any(when.get(p, 7) < t for p in prep[c]):
                gaps.append((mask, c))
        for earlier, later in [('ENSDELT111', 'ENSDELT211'), ('GOSPHIL111', 'GOSPHIL212'),
                               ('BENGATE102', 'HCBPSYC211')]:
            require(later not in when or when.get(earlier, 7) < when[later], f'Review {later}/{mask}')
        key = f'zeeland-{mask}'
        records[key] = academic.fixture(key, plan)

    require(gaps == [(127, 'BENECON314')], f'Review advisory preparation {gaps}')
    require(len(valid) == len(set(curricula.values())) == 112, 'Unexpected or repeated course sets')
    require(course_info.keys() - set().union(*curricula.values()) == {'GOSLAWJ212'}, 'Review unused courses')
    require(failures == Counter(courses=8, advanced=6, autumn=2), f'Review blocked masks {failures}')
    edges = 0
    for mask, codes in curricula.items():
        for group in groups[1:]:
            bit = group['bit']
            if mask & bit and mask ^ bit in valid:
                removed = codes - curricula[mask ^ bit]
                require(any(course_info[c]['group'] == group['key'] for c in removed),
                        f'No change after removing {group["key"]} from {mask}')
                edges += 1
    result = academic.validator(records)
    require(result.returncode == 0 and result.stdout.startswith(f'{len(records)} canonical records pass'),
            result.stdout + result.stderr)
    print(result.stdout.strip())
    print(f'{len(curricula)} unique course sets, {edges} valid removals, {fixes} verified recovery choices.')
    print(f'Unsupported selections by reason: {dict(failures)}. Advisory gaps: {gaps}.')


if __name__ == '__main__':
    validate()
