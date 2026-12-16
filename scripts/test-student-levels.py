"""Exercise the delivery gate and actual batch registration on disposable data."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / 'scripts/validate-course-feasibility.py'


def run(args, expected=None):
    result = subprocess.run(args, capture_output=True, text=True)
    if expected is None:
        if result.returncode:
            raise AssertionError(result.stderr)
    elif not result.returncode or expected not in result.stderr:
        raise AssertionError(f'Expected rejection containing {expected!r}: {result.stderr}')


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for name in ('.gitignore', 'pilot/shiny/student-data.R', 'pilot/shiny/data/access_codes.json',
                 'scripts/student-private-workflow.R', 'scripts/add-students-private.R'):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, root / name)
    register = ['Rscript', root / 'scripts/add-students-private.R', '--quiet']
    # Two courses in the public fixture are no longer offered in their terms.
    fixture = (ROOT / 'data/test-fixtures/student-current-production.json').read_text()
    record = json.loads(fixture.replace('BENBUSI211', 'DISCOMP212').replace('BENECON314', 'ENSECOL312'))
    path = root / 'private/student-records' / (record['id'] + '.json')
    path.parent.mkdir(parents=True)
    check = [sys.executable, CHECK, path]
    courses = [c for p in record['programmes'][1:]
               for s in p['schedule']['semesters'] for c in s['courses']]
    for course in courses:
        course['level'] = 0
    path.write_text(json.dumps(record))
    index = root / 'private/student-access.json'
    run(check, 'expected numeric level')
    assert not index.exists()
    run(register, 'expected numeric level')
    assert json.loads(index.read_text())['entries'] == []

    draft = root / 'draft.json'
    path.rename(draft)
    prepare = [sys.executable, CHECK, draft, '--prepare-student', path]
    # An unrelated registration failure must also block output after derivation.
    original = draft.read_bytes()
    record['comparator']['primarySourceUrl'] = ''
    draft.write_text(json.dumps(record))
    run(prepare, 'comparator.primarySourceUrl')
    assert not path.exists()
    draft.write_bytes(original)
    run(prepare)
    assert draft.read_bytes() == original
    run(prepare, 'already exists')
    corrected = path.read_bytes()
    run(check)
    assert json.loads(index.read_text())['entries'] == []
    record = json.loads(corrected)
    first = record['programmes'][1]['schedule']['semesters'][0]['courses'][0]
    for programme in record['programmes'][1:]:
        for semester in programme['schedule']['semesters']:
            for course in semester['courses']:
                assert course['level'] == int(course['code'][-3])
    assert first['level'] == 1
    del first['level']
    path.write_text(json.dumps(record))
    run(check, 'expected numeric level 1')
    run(register, 'expected numeric level 1')
    for bad in (0, 2, 200, 311, 112, '1', None):
        first['level'] = bad
        path.write_text(json.dumps(record))
        run(check, 'expected numeric level 1')
        run(register, 'expected numeric level 1')
    assert json.loads(index.read_text())['entries'] == []
    path.write_bytes(corrected)
    run(register)
    assert path.read_bytes() == corrected
    registered = {path: corrected}

    # Earlier deliveries stored the level band or the exact course number.
    for encoding in ('hundreds', 'suffix'):
        variant = json.loads(corrected)
        variant['id'] += '-' + encoding
        for programme in variant['programmes'][1:]:
            for semester in programme['schedule']['semesters']:
                for course in semester['courses']:
                    course['level'] = (course['level'] * 100 if encoding == 'hundreds'
                                       else int(course['code'][-3:]))
        target = path.with_name(variant['id'] + '.json')
        registered[target] = json.dumps(variant).encode()
        target.write_bytes(registered[target])
        run([sys.executable, CHECK, target])
        run(register)

    assert {e['recordId'] for e in json.loads(index.read_text())['entries']} == {
        file.stem for file in registered}
    for file, original in registered.items():
        assert file.read_bytes() == original
    print('All three numeric encodings passed read-only validation and batch registration unchanged.')
