"""Read-only, offline verification. Supply files outside the checkout. Never export records."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / '_study-options-pilot'
sys.path.insert(0, str(PILOT))
from alumni import reviewed_selection  # noqa: E402


class VerificationError(Exception):
    """A fixed message that never includes private values."""


def require(result, reason):
    if not result:
        raise VerificationError(reason)


def rows(book, sheet):
    data = iter(book[sheet].values)
    next(data)
    return data


def matches(tracks, group):
    # The two historical routes to film and media count as one subject.
    return len({'FTME' if t == 'THEA' else t for t in tracks.intersection(group)}) >= 2


def check(coverage, review, source):
    options = json.loads((PILOT / 'options.json').read_text(encoding='utf-8'))
    public = json.loads((PILOT / 'destinations.json').read_text(encoding='utf-8'))
    require(len(options) == 7 and reviewed_selection(coverage, options) == public,
            'Approved public labels or qualifications have changed.')
    keys = {(o['source'], o['alternative']): o for o in options}
    book = load_workbook(coverage, read_only=True, data_only=True)
    metadata = ' '.join(str(row[2]) for row in rows(book, 'Method and sources'))
    for path in (source, review, ROOT / 'data/reference/ucr_courses_enriched.xlsx'):
        require(sha256(path.read_bytes()).hexdigest() in metadata,
                'Source fingerprint changed. Repeat the offline review.')
    # Verify all course links in the public matcher against the reviewed crosswalk.
    # No private rows are copied to the site or printed by this comparison.
    client = (ROOT / 'degree-lab/destinations.js').read_text(encoding='utf-8')
    fields = re.findall(r"^  ([A-Z]{4}): \[(.*)\],$", client, re.MULTILINE)
    crosswalk = {r[0]: r[4:6] for r in rows(book, 'Course crosswalk')}
    require(len(fields) == 14, 'Historical subject vocabulary changed.')
    for field, lists in fields:
        codes = re.findall(r"'([^']+)'", lists)
        for i in range(2):
            public_codes = set(codes[i].split()) if i < len(codes) else set()
            require(public_codes == {c for c, links in crosswalk.items() if links[i] == field},
                    'A primary or secondary course link differs from the reviewed crosswalk.')
    original = load_workbook(source, read_only=True, data_only=True)
    sheet = iter(original.active.values)
    require(tuple(next(sheet)) == tuple(f'{prefix}{idx+1}' for prefix, total in
            [('track', 6), ('deg', 3), ('job', 5)] for idx in range(total)), 'Unexpected export format.')
    raw = dict(enumerate(sheet, 2))
    original.close()
    tracks = {i: {s.split(';')[0].strip() for s in r[:6] if s} for i, r in raw.items()}
    eligible = {}
    seen = set()
    review_book = load_workbook(review, read_only=True, data_only=True)
    for name, columns, status, identifier, kind in [
            ('First degrees', 'G', 11, 14, 'Postgraduate'),
            ('Jobs', 'JKLMN', 9, 13, 'Employer')]:
        for row in rows(review_book, name):
            cell, i = row[:2]
            require(cell[0] in columns and cell[1:] == str(i) and cell not in seen,
                    'Review coverage does not match the evidence scope.')
            seen.add(cell)
            require(raw[i][ord(cell[0]) - 65] == row[2 if columns == 'G' else 3],
                    'Reviewed entry no longer agrees with source.')
            if row[status] == 'Eligible':
                require(row[identifier], 'Missing canonical destination.')
                eligible[cell] = (i, kind, row[identifier])
    review_book.close()
    require(seen == {f'{c}{i}' for i, r in raw.items() for c in 'GJKLMN' if r[ord(c) - 65]},
            'A first degree or employment entry has been missed.')

    # Independently reconstitute the candidate pools, including empty groups.
    cohorts = {}
    for r in rows(book, 'Shortlist coverage'):
        key = r[:2]
        if key not in keys:
            continue
        group = set(keys[key]['tracks'])
        require(set(re.findall('[A-Z]{4}', r[3])) == group, 'Track rule changed.')
        cohort = {i for i, taken in tracks.items() if matches(taken, group)}
        cohorts[key] = cohort
        pools = [{dest for i, kind, dest in eligible.values() if kind == label and i in cohort}
                 for label in ('Employer', 'Postgraduate')]
        require((len(cohort), *map(len, pools)) == (r[4], r[5], r[10]),
                'Historical or eligible pool differs from the review.')
    require(cohorts.keys() == keys.keys(), 'Missing reference curriculum.')

    selected = {k: set() for k in keys}
    for r in rows(book, 'Ranking evidence'):
        key = r[:2]
        if key not in keys or r[4] != 'Selected':
            continue
        require(r[12] in eligible, 'Ineligible source entry.')
        i, kind, dest = eligible[r[12]]
        require(i in cohorts[key] and kind == r[3] and dest == r[15] and r[11],
                'Selection lacks reviewed academic evidence in its cohort.')
        require(r[9] in {'Direct (pilot)', 'Related (pilot)'}, 'Review criterion changed.')
        selected[key].add((r[6], r[7]))
    book.close()
    for k, option in keys.items():
        group = public[option['slug']]
        programmes = group.get('masters', group.get('postgraduate'))
        expected = {*map(tuple, programmes), *((e, None) for e in group['employers'])}
        require(selected[k] == expected, 'Evidence does not reconcile to public labels.')
        print(option['title'], len(programmes), 'programmes,', len(group['employers']), 'employers')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    for name in ('coverage', 'review', 'source'):
        args.add_argument(name, type=Path)
    try:
        files = vars(args.parse_args())
        require(all(not path.resolve().is_relative_to(ROOT) for path in files.values()),
                'Private inputs must be outside the repository.')
        check(**files)
    except VerificationError as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit('Offline verification failed. Check source versions and schemas privately.')
