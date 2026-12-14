#!/usr/bin/env python3
"""Replay the independent review offline. Python 3.10+ and openpyxl.

Reads candidate rows and the exact retained sections only. Recorded reviewer judgments remain
in candidate_cases.csv. A failed fingerprint requires a new comparison with the
source, not automatic acceptance. This script never edits the review or workbook.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent / 'Admissions-Test.xlsx'
ORIGINAL = HERE / 'blind_cases.csv'
REVIEW = HERE / 'candidate_cases.csv'
EVIDENCE = HERE.parent / 'evidence'
KEY = ('programme_id', 'intake', 'route_id', 'condition_id')
GRE = 'GRE reasoning matrix'
NVAO = 'NVAO-listed programmes'
PRES = 'Dutch pre-masters for International Business'
PORT = 'Maastricht International Business portfolio and English evidence'
TIL = 'Tilburg methodology and statistics checklist'
SOURCES = {k: '2026-11-08-ma-32.md' for k in (GRE, NVAO, PRES)}
SOURCES.update({PORT: 'batch-01-2027-09.md', TIL: 'batch-02-2027-09.md'})


def require(ok, message):
    if not ok:
        raise ValueError(message)


def csv_rows(file):
    found = {}
    with file.open(encoding='utf-8-sig', newline='') as stream:
        for record in csv.DictReader(stream):
            tag = record['case_id']
            require(tag and tag not in found, f'{file.name}: duplicate or missing case {tag}')
            found[tag] = record
    return found


def index_candidates(file):
    book = load_workbook(file, read_only=True, data_only=False)
    try:
        table = book['admission_requirements'].values
        fields = next(table)
        require(len(fields) == len(set(fields)), 'Repeated column names')
        by_key = {}
        for cells in table:
            row = dict(zip(fields, cells))
            if row['row_state'] != 'candidate':
                continue
            key = tuple(row[k] for k in KEY)
            require(all(key) and key not in by_key, f'Missing or duplicate candidate {key}')
            by_key[key] = row
        return by_key
    finally:
        book.close()


def support(tag):
    if tag in {'B32-01','B32-02','B32-03','B32-04','B32-05','N32-02'}:
        return GRE
    if tag in {'B32-09', 'B32-10'}:
        return PORT
    if tag in {'B32-11', 'B32-12'}:
        return NVAO
    return {'B32-14': PRES, 'B45-02': TIL}.get(tag)


def section(name):
    if not name:
        return ''
    text = (EVIDENCE / SOURCES[name]).read_text(encoding='utf-8-sig')
    # Ignore all material outside the operative table or extract.
    header = ('### ' if name == PORT else '## ') + name + '\n'
    require(text.count(header) == 1, f'Missing or ambiguous section {name}')
    body = text.split(header, 1)[1].split('\n## ', 1)[0].strip()
    if name == NVAO:
        body = body.split('### Masters (NL)', 1)[0].strip()
    require(bool(body), f'Empty section {name}')
    return body


def cited(case, idx):
    prefix = tuple(case[f] for f in KEY[:3])
    selected = {}
    for pair in case['condition_revisions'].split('|'):
        cid, rev = pair.rsplit('@', 1)
        key = (*prefix, cid)
        require(key in idx, f'{case["case_id"]} missing candidate {key}')
        row = idx[key]
        require(cid not in selected and str(row['revision']) == rev,
                f'{case["case_id"]} repeated key or revision changed: {key}')
        require(all(row[k] for k in ('source_rule', 'source_url', 'source_section', 'verified_on')),
                f'{case["case_id"]} incomplete evidence {key}')
        selected[cid] = row
    return selected


def digest(case, idx):
    """Fingerprint each answer, exact candidate rows, and retained evidence used."""
    review = {k: v for k, v in case.items() if k != 'review_sha256'}
    payload = [review, cited(case, idx), section(case['retained_section'])]
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def matrix():
    block = section(GRE).split('```text\n', 1)[1].split('```', 1)[0]
    table = {}
    for row in block.strip().splitlines():
        v, *cells = row.split()
        require(len(cells) == 41 and set(cells) <= {'-', '+', '++'},
                f'Bad GRE cells at verbal {v}')
        require(int(v) == 130 + len(table), f'Bad GRE row order or duplicate {v}')
        table[int(v)] = dict(enumerate(cells, start=130))
    require(len(table) == 41, 'GRE row count changed')
    return table


def semantic_checks(cases, index):
    # These are independently chosen examples. They do not attempt to adjudicate
    # free-text rules or replace the independent source review.
    def rows(tag):
        return cited(cases[tag], index)

    def has(tag, condition, *words, field='source_rule'):
        value = rows(tag)[condition][field] or ''
        require(all(w.casefold() in value.casefold() for w in words),
                f'{tag}: recheck {condition} {field}')

    def score(tag, condition, op, unit):
        row = rows(tag)[condition]
        require((row['operator'], row['unit']) == (op, unit), f'{tag}: operator or unit')
        return row['value']

    def result(tag, outcome):
        require(cases[tag]['candidate_result'] == outcome, f'{tag}: expected {outcome}')

    def options(tag):
        groups = defaultdict(set)
        for cid, row in rows(tag).items():
            if row['choice_group_id'] and row['condition_type'] == 'required':
                groups[row['option_id']].add(cid)
        return groups

    def pool(tag, first, second):
        a, b = rows(tag)[first], rows(tag)[second]
        require(a['credit_pool_id'] and a['credit_pool_id'] == b['credit_pool_id'],
                f'{tag}: shared pool lost')

    for tag, ec in [('B04-01', 7.5), ('B04-02', 7)]:
        result(tag, 'meets' if ec >= score(tag, 'methods', 'min', 'EC') else 'near_miss')
    has('B04-04', 'delivery', '60 EC', 'one year', 'Dutch')
    has('N04-01', 'single-gap', 'one gap', 'unresolved')
    for tag, subjects in [('B07-01', {'psychonomics', 'design-statistics'}),
                          ('B07-02', {'biophysics', 'psychonomics'}),
                          ('N07-01', {'psychonomics', 'neuroscience'})]:
        opts = options(tag)
        require(len(opts) == 2 and all(len(g) == 2 for g in opts.values()), f'{tag}: pairs lost')
        result(tag, 'meets' if any(g <= subjects for g in opts.values()) else 'near_miss')
    has('N07-01', 'design-statistics', 'both experimental design and statistics')
    has('B07-04', 'scholarship-scope', 'degree from the Netherlands excludes')
    has('B07-04', 'deadline', '1 May 2027')
    result('B07-04', 'inapplicable')

    has('N08-02', 'credit-conversion', '28 hours')
    result('N08-02', 'meets' if 280 / 28 >= score('N08-02','writing','min','EC') else 'near_miss')
    require(rows('B08-03')['checklist-topics']['evidence_state'] == 'inaccessible',
            'B08-03: topic evidence now differs')
    has('N08-01', 'visa-file', 'tuition', '30 June 2027', '23:59:59 CET')
    for tag, upper, intro, unknown in [('B22-01',48,15,0), ('B22-02',47,13,0), ('B22-03',47,12,1)]:
        pool(tag, 'subject-credits', 'introductory-cap')
        target = score(tag, 'subject-credits', 'min', 'EC')
        cap = score(tag, 'introductory-cap', 'max', 'EC')
        low = upper + min(intro + unknown, cap)
        high = upper + unknown + min(intro, cap)
        result(tag, 'meets' if low >= target else 'near_miss' if high < target else 'unresolved')
    for tag in ('B22-04', 'N22-01'):
        has(tag, 'permit-deadline', '1 March 2027', '23:59 CET')
    require(score('B28-01', 'advanced-count', 'stated', 'courses') == 3 and
            score('B28-01', 'advanced', 'stated', 'EC') == 20,
            'B28-01: preserve both named figures without inferring a minimum')
    has('N28-01', 'advanced-count', 'different load', 'unconfirmed')
    has('B28-06', 'extension-notice', '2 April', '1 June')

    cells = matrix()
    for tag, v, q, aw, agency in [('B32-01',150,157,3.5,True), ('B32-02',150,158,3.5,True),
                                   ('B32-03',150,167,3.5,True), ('B32-04',150,167,3.0,True),
                                   ('B32-05',130,170,3.5,True), ('N32-02',154,165,3.5,False)]:
        has(tag, 'test-dispatch', 'GMAT or GRE only', field='applies_if')
        floor = score(tag,'gre-writing','min','GRE writing score')
        decision = {'-':'near_miss', '+':'review', '++':'eligible'}[cells[v][q]]
        result(tag, decision if aw >= floor and agency else 'near_miss')
    require(cells[170][130] == '-' and cells[150][166] == '+' and cells[154][165] == '++',
            'Check GRE orientation and higher threshold')
    require(options('B32-07') == {'gmat-old': {'gmat-old-total', 'gmat-old-writing'}},
            'B32-07: old GMAT option malformed')
    require(score('B32-07','gmat-old-writing','min','GMAT writing score') == 4 and
            rows('B32-06')['old-gmat-validity']['evidence_state'] == 'conflict',
            'B32-06 or B32-07: check GMAT writing and validity separately')
    has('B32-09', 'test-dispatch', 'GMAT or GRE only', field='applies_if')
    require('120 words' in section(PORT) and 'single-authored' in section(PORT),
            'B32-09: recheck portfolio limits')
    require('| Philosophy, Politics and Economics | Universiteit Utrecht |' in section(NVAO) and
            '| Business Analytics | Universiteit Maastricht |' in section(NVAO) and
            '| Tilburg University | Strategic Management: Consultancy |' in section(PRES),
            'B32-11 through B32-14: check exact qualification matches')
    has('B32-12','route-overlap','Business Analytics','precedence')
    has('B32-13','degree','Business Analytics')
    has('N32-01','feb-non-eea','1 November 2026')
    has('N32-01','feb-permit','30 November 2026')
    has('N32-01','feb-final','31 January 2027')

    has('B41-02','dutch-date','31 July')
    has('B41-02','visa-date','before 1 June')
    require(rows('N41-01')['deadline']['evidence_state'] == 'conflict',
            'N41-01: verify EU/EEA conflict')
    has('N42-01','methods','both quantitative and qualitative')
    require(rows('N42-01')['gpa']['condition_type'] == 'selection', 'N42-01: GPA no longer selection')
    for tag, total, proof in [('N43-01',18,9), ('N43-02',19,8)]:
        pool(tag,'calculus-analysis','rigorous-analysis')
        has(tag,'rigorous-analysis','subset of calculus-analysis',field='relation')
        ok = total >= score(tag,'calculus-analysis','min','EC') and proof >= score(tag,'rigorous-analysis','min','EC')
        result(tag,'meets' if ok else 'near_miss')
    require(score('N43-01','workload','equal','hours per credit') == 28, 'N43-01: workload')
    has('N43-03','prior-degree','pending','comparable Dutch degree',field='applicant_scope')
    has('N43-04','housing','1 May','1 July')
    limit = score('N44-01','questionnaire','max','words per response')
    result('N44-01','near_miss' if max(401,399) > limit else 'meets')
    has('N44-01','questionnaire','Response 1','Response 2','Appendix A',field='accepted_evidence')
    has('N44-02','identity-cycle','60866','60822')
    has('N44-03','test-reservation','doubts')
    has('B45-01','registration','no longer enrolled')
    result('B45-01','unresolved')
    require('logistic regression' in section(TIL), 'B45-02: check retained topic list')
    has('B45-03','deadline','before 1 July')
    has('B45-03','permit-deadline','by 1 April')
    has('N45-01','opening','1 October')
    has('N45-01','permit-winter-deadline','by 1 October')
    has('N45-02','degree','Psychology','Sociology',field='applicant_scope')
    has('B41-03', 'application', '31 July 2027', 'no processing guarantee')
    has('B41-03', 'proof-date', '15 August 2027')
    has('B41-03', 'failure', '24 months')
    has('N42-02', 'fee-waiver', 'must request', 'two business days')
    require(rows('B45-04')['historical-english']['cycle_basis'] == '2026-27 only',
            'B45-04: recheck year of historical exemption')


def verify(book):
    cases = csv_rows(REVIEW)
    baseline = csv_rows(ORIGINAL)
    index = index_candidates(book)
    require(set(baseline) == {cid for cid in cases if cid.startswith('B')} and len(baseline) == 45,
            'Original 45 questions are incomplete or duplicated')
    require(len(cases) == 65 and len({c['programme_id'] for c in cases.values()}) == 11,
            'Independent case coverage changed')
    keys = set()
    changed = []
    for cid, case in cases.items():
        require(case['retained_section'] == (support(cid) or ''), f'{cid} wrong evidence section')
        require(case['candidate_answer'] and case['limits'], f'{cid} missing answer or qualification')
        if cid in baseline:
            before = baseline[cid]
            require(all(case[f] == before[f] for f in (*KEY[:3], 'question')),
                    f'{cid} changed question or scope')
            require(case['comparison'] in {'agrees','changed','qualified'}, f'{cid} invalid comparison')
            require((case['comparison'] == 'changed') ==
                    (before['result'] != case['candidate_result']), f'{cid} comparison mismatch')
        else:
            require(case['comparison'] == 'new', f'{cid} unexpected baseline')
        for row in cited(case, index).values():
            keys.add(tuple(row[f] for f in KEY))
        if case['review_sha256'] != digest(case,index):
            changed.append(cid)
    require(not changed, 'Independently recheck changed rows, answers or extracts for ' + ', '.join(changed))
    semantic_checks(cases, index)
    print(f'PASS | {len(cases)} case records | {len(keys)} distinct cited candidate keys '
          f'| {len({(p,r) for p,t,r,c in keys})} programme/route pairs '
          f'| {len({(p,t,r) for p,t,r,c in keys})} programme/intake/route combinations')
    print(f'{len(index)} candidates in workbook. Only rows with row_state=candidate were indexed.')
    print('Compared with original:', dict(Counter(c['comparison'] for c in cases.values())))
    print('Current case results:', dict(Counter(c['candidate_result'] for c in cases.values())))
    print('All cited records and retained extracts match the independent review. '
          'Selected logic checks passed. No source was reverified online.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path, default=BOOK)
    verify(parser.parse_args().workbook)
