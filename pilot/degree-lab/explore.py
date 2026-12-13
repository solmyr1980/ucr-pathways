"""Build the Explore prefixes and their timing notes. See explore.md for the evidence."""
import json
from pathlib import Path
from reference import academic

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1] / 'degree-lab'
SLIDES = HERE.parent / 'curriculum-video/degree-choice/story-schedules.json'

# Title, three contrasts and two spring options alongside methods. Start from
# the slide data for the first row so the presenter gets the original slots.
OPENINGS = [
    ('Data, behaviour and persuasion', None, 'HCBCOGN312 ENSENVI112'),
    ('Markets, sustainability and the mind', 'BENECON111 ENSGATE101 HCBGATE102', 'ENSGATE201 HCBCOGN312'),
    ('Programming, law and the environment', 'DISGATE101 GOSGATE102 ENSGATE101', 'ENSGATE201 MCCLITR112'),
    ('Economics, life science and film', 'BENECON111 HCBGATE101 MCCMEDI111', 'HCBCOGN112 DISARIN111'),
    ('Enterprise, politics and sustainability', 'BENGATE101 GOSPOLI111 ENSGATE101', 'ENSGATE201 MCCHEAM112'),
    ('Code, behaviour and literature', 'DISGATE101 HCBGATE102 MCCLITR111', 'HCBCOGN312 GOSHIST112'),
    ('Markets, programming and history', 'BENECON111 DISGATE101 GOSHIST111', 'ENSECOL112 HCBPSYC111'),
    ('Economics, society and the environment', 'BENECON111 GOSSOCI111 ENSGATE101', 'ENSGATE201 BENLEAD112'),
    ('Coasts, art and the brain', 'ENSDELT111 MCCHEAM111 HCBGATE102', 'HCBCOGN312 BENLEAD112'),
    ('Programming, sustainability and behaviour', 'DISGATE101 ENSGATE101 HCBGATE102', 'ENSGATE201 HCBCOGN312'),
]
NOTES = {
    'BENECON111': 'Introduction to Economics runs only in semester 1.',
    'HCBCOGN312': 'Psycholinguistics runs only in semester 2 and requires Introduction to Brain & Behavior in semester 1.',
    'ENSSUST315': 'Spatial Planning runs only in semester 4. You need Sustainability Essentials I and then II in two earlier semesters.',
}


def earliest(ref, prefix):
    """First possible term per course, ignoring competition for the same slot."""
    seen = {c: t for t, row in enumerate(prefix, 1) for c in row}
    for t, term in enumerate(academic.TERMS, 1):
        if t <= len(prefix):
            continue
        seen.update({c: t for c, row in ref.items()
                     if c not in seen and row[term] == 'X'
                     and (row['preq1'] == 'NONE' or row['preq1'] in seen)})
    return seen


def generate():
    slides = academic.read_json(SLIDES)['find']['semesters'][0]['courses']
    mapping = academic.read_json(HERE / 'mapping.json')
    ref = academic.reference()
    rows = []
    for title, fall, spring in OPENINGS:
        plan = [[academic.PPD, *fall.split()] if fall else [c['code'] for c in slides],
                ['BENGATE102', 'DISGATE102', *spring.split()]]
        fields = [[next(iter(mapping[c]['direct']), None) for c in term if c != academic.PPD]
                  for term in plan]
        # Pick one featured subject per tile. The full mapping remains available.
        if 'ENSGATE101' in plan[0]:
            fields[0][plan[0].index('ENSGATE101') - 1] = 'SUST'
        loss = []
        for n in (1, 2):
            reachable = earliest(ref, plan[:n])
            # Compare with recommended starts. The semester-one partner
            # research project is excluded from all recommended starts.
            missed = set(ref) - reachable.keys() - {'ENSSUST313'}
            assert missed <= NOTES.keys(), missed
            loss.append({f: NOTES[c] for c in sorted(missed) for f in mapping[c]['direct']})
        rows.append(dict(title=title, plan=plan, fields=fields, loss=loss))
    return rows


if __name__ == '__main__':
    (SITE / 'explore.json').write_text(json.dumps(generate(), ensure_ascii=False, indent=2) + '\n',
                                       encoding='utf-8')
