"""Generate 12 reference objectives, never schedules, for the on-device check."""
import json
from pathlib import Path
from reference import Evidence, Scenario

samples = [
    (2, 'keep', 'PSYC ECON ARIN', 'pps'),
    (2, 'deepen', 'PSYC ECON ARIN', 'pps'),
    (4, 'keep', 'PSYC ECON ARIN', 'pps'),
    (5, 'keep', 'PSYC ECON', 'sp'),
    (1, 'deepen', 'PSYC ENVI ECOL SUST', 'sppp'),
    (1, 'keep', 'PSYC DATA ARIN COMP', 'pppp'),
    (2, 'deepen', 'PSYC LITR MEDI COMM', 'epps'),
    (3, 'keep', 'PSYC LEAD BUSI ENTR', 'pspe'),
    (4, 'deepen', 'PSYC LIFE BIOM COGN', 'sppe'),
    (3, 'keep', 'PSYC SOCI LAWJ POLI', 'ssss'),
    (1, 'keep', 'PSYC MATH DELT HEAM', 'sppp'),
    (2, 'deepen', 'PSYC HIST PHIL ENVI', 'epsp')
]

if __name__ == '__main__':
    ranks = {'p':'primary', 's':'secondary', 'e':'explore'}
    evidence = Evidence()
    tests = []
    for t, mode, keys, priority in samples:
        priorities = {k:ranks[r] for k,r in zip(keys.split(), priority, strict=True)}
        request = dict(semester=t, mode=mode, priorities=priorities)
        score, solution = Scenario(evidence, request).solve()
        print(t, mode, keys, score, {k:list(solution['allocation'].values()).count(k) for k in priorities})
        tests.append(dict(input=request, expected=score))
    target = Path(__file__).resolve().parents[2] / 'degree-lab/device.json'
    target.write_bytes((json.dumps(tests, separators=(',', ':')) + '\n').encode())
