"""Reproducible, solver-independent scenarios. Print as JSON or import cases()."""
import json
from itertools import combinations

# The first eight sets include shared content or preparation. The other
# sixteen permute the second and third columns to mix unrelated fields.
GROUPS = (
    ('ARIN', 'DATA', 'ECON'), ('ECOL', 'SUST', 'ENVI'),
    ('MEDI', 'COMM', 'LITR'), ('SOCI', 'POLI', 'LAWJ'),
    ('BIOM', 'LIFE', 'COGN'), ('LEAD', 'ENTR', 'BUSI'),
    ('HEAM', 'HIST', 'PHIL'), ('MATH', 'COMP', 'DELT'),
)
OTHERS = sorted(s for row in GROUPS for s in row)
LEVELS = ('primary', 'secondary', 'explore')
MODES = ('keep', 'deepen')


def cases():
    sample = []

    def add(semester, mode, fields, ranks):
        priorities = dict(zip(('PSYC', *fields), (LEVELS[i] for i in ranks), strict=True))
        sample.append(dict(semester=semester, mode=mode, priorities=priorities))

    # 360 singles. Every additional interest at every cutoff at each priority.
    for i, subject in enumerate(OTHERS):
        for j in range(3):
            for t in range(1, 6):
                add(t, MODES[(i+j) % 2], [subject], [(i+j+1) % 3, j])

    # 276 pairs, each once. Cycle through all 27 priority combinations.
    for i, pair in enumerate(combinations(OTHERS, 2)):
        add(1 + i % 5, MODES[i % 2], pair, [i//9 % 3, i//3 % 3, i % 3])

    # 240 triples. Three appearances per field, including priority ties.
    # Preserve the priorities across timings and both policies for each triple.
    ranks = ((1, 0, 0, 0), (0, 0, 0, 0), (0, 1, 1, 2), (1, 1, 1, 1),
             (0, 1, 2, 0), (2, 0, 1, 0), (2, 2, 2, 2), (2, 1, 0, 2))
    for k in range(3):
        for i, (first, _, _) in enumerate(GROUPS):
            triple = (first, GROUPS[(i+k) % 8][1], GROUPS[(i+3*k) % 8][2])
            for t in range(1, 6):
                for mode in MODES:
                    add(t, mode, triple, ranks[(i+3*k) % 8])
    if len({json.dumps(x, sort_keys=True) for x in sample}) != 876:
        raise ValueError('Unexpected duplicate case')
    return sample


if __name__ == '__main__':
    print(json.dumps(cases(), separators=(',', ':')))
