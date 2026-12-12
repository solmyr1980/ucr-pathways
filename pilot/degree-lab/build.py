"""Compile the field evidence and frozen example for the browser pilot."""
import hashlib
import json
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE = ROOT / 'data/reference/ucr_courses_enriched.xlsx'
ORIGINAL = HERE.parent / 'degree-simulator/original.json'
BLOB = '22783315e6d5510522d16a72281859dd62a05294'
FROZEN = 'b66c46b6d5055206d7c5a0497aaa059b74a1970e39a88be872c880a635ca0bab'
HEADERS = ('dep track osiris description2 name preq1 deplabel tracklabel '
           '2025h2 2026h1 2026h2 2027h1 2027h2 2028h1 2028h2 2029h1 '
           'outline_source outline_semester profile discipline topics methods').split()
TERMS = ['2026h2', '2027h1', '2027h2', '2028h1', '2028h2', '2029h1']
DISPLAY = {'MEDI': 'Film and media', 'COGN': 'Cognitive science', 'ENVI': 'Environmental studies'}
ORIGINAL_PSYCHOLOGY = {'HCBGATE102', 'HCBPSYC111', 'HCBPSYC212', 'HCBPSYC311',
                       'HCBPSYC312', 'HCBPSYC314', 'HCBPSYC315'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_workbook():
    data = REFERENCE.read_bytes()
    blob = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
    require(blob == BLOB, f'Workbook changed to {blob}. Recheck offerings and field evidence.')
    workbook = openpyxl.load_workbook(REFERENCE, data_only=True)
    records = workbook.active.values
    headers = list(next(records))
    require(headers == HEADERS and set(TERMS) <= set(headers), 'Unexpected workbook columns or cohort')
    courses = {}
    groups = {}
    fields = {}
    for values in records:
        if not any(values):
            continue
        row = dict(zip(headers, values))
        code = row['osiris']
        require(code and code not in courses, f'Invalid or repeated course code {code}')
        field = row['track']
        if field not in ('GATE', 'PPDE'):
            fields[field] = DISPLAY.get(field, row['tracklabel'].capitalize())
            groups.setdefault(row['deplabel'], set()).add(field)
        courses[code] = row
    workbook.close()
    return fields, {k: sorted(v, key=fields.get) for k, v in groups.items()}, courses


def compile_catalog():
    raw = ORIGINAL.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == FROZEN, 'Changed psychology example')
    original = json.loads(raw)
    fields, groups, rows = read_workbook()
    mapping = json.loads((HERE / 'mapping.json').read_text(encoding='utf-8'))
    require(mapping.keys() == rows.keys(), 'Review assignments for all course codes')
    require(len(fields) == 25 and sum(map(len, groups.values())) == 25, 'Expected 25 fields')
    courses = {}
    for code, row in rows.items():
        evidence = mapping[code]
        direct, support = evidence['direct'], evidence['support']
        labels = direct + support
        require(set(labels) <= fields.keys() and len(set(labels)) == len(labels), f'{code}: invalid field')
        require(bool(labels) == (code != 'ACCPPDE101'), f'{code}: review academic contribution')
        require(evidence['why'].strip() and set(evidence) == {'why', 'direct', 'support'}, f'{code}: rationale')
        require(row['preq1'] == 'NONE' or row['preq1'] in rows, f'{code}: unrecognized prerequisite')
        require(all(row[t] in (None, 'X') for t in TERMS), f'{code}: unexpected offering flag')
        courses[code] = dict(name=row['name'].strip(), preq=row['preq1'],
                             terms=[i for i, t in enumerate(TERMS, 1) if row[t] == 'X'],
                             description=(row['profile'] or row['description2']).strip(), **evidence)
    require(set(fields) == {s for c in courses.values() for s in c['direct']}, 'Field missing direct study')
    for code, course in courses.items():
        seen = {code}
        prior = course['preq']
        while prior != 'NONE':
            require(prior not in seen, f'{code}: circular prerequisites')
            seen.add(prior)
            prep = courses[prior]
            require(set(course['direct']) <= set(prep['direct'] + prep['support']),
                    f'{code}: review preparation in {prior}')
            prior = prep['preq']
    start = {c for term in original for c in term} - {'ACCPPDE101'}
    require({c for c in start if 'PSYC' in mapping[c]['direct']} == ORIGINAL_PSYCHOLOGY,
            'Review psychology allocation in the frozen plan')
    require(mapping['HCBGATE102']['direct'] == ['PSYC'], 'Keep the psychology gateway allocation')
    require(all('PSYC' in mapping[c]['support'] for c in start - ORIGINAL_PSYCHOLOGY),
            'Review original course contribution')
    return dict(fields=fields, groups=groups, courses=courses, original=original)


if __name__ == '__main__':
    data = compile_catalog()
    target = ROOT / 'degree-lab/catalog.json'
    target.parent.mkdir(exist_ok=True)
    target.write_bytes((json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
    print(f"{len(data['courses'])} courses, {len(data['fields'])} fields, {len(data['groups'])} clusters")
