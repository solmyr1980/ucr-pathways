"""Build the 25 starting programmes from ranked course sets and planned terms."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from build import compile_catalog
from reference import academic

root = Path(__file__).resolve().parents[2]
site = root / 'degree-lab'
data = compile_catalog()
courses = data['courses']
prep = json.loads((site / 'preparation.json').read_text())
# Direct courses come from the reviewed mapping. Rank complements by their
# contribution to the question, with alternative routes for timetable limits.
profiles = {}
def profile(key, question, codes):
    profiles[key] = (question, codes.split())

profile('BUSI', 'How do firms finance growth, understand customers and manage risk?',
    'BENGATE102 ECON111 ECON212 ECON211 ECON312 ECON314 LEAD312 LEAD311 LEAD211 DATA111 ENTR111 LEAD112 PSYC111 ECON311 LEAD111 COMM311 COMM111 GOSGATE102 LAWJ311 SOCI212')
profile('ECON', 'How do markets, public policy and individual decisions interact?',
    'BENGATE102 BENGATE101 BUSI112 POLI112 POLI312 DATA111 MATH314 DISGATE102 LEAD312 PSYC111 POLI111 POLI311 SOCI111 PHIL212 LEAD311 ENTR311 SOCI212 LAWJ111 POLI212 ENTR312 DATA211')
profile('ENTR', 'How does a product idea become a viable business?',
    'BENGATE102 BUSI112 BUSI211 BUSI311 BUSI312 ENTR312 ECON111 ECON212 ECON314 LEAD111 LEAD112 LEAD211 LEAD311 LEAD312 COMM111 COMM311 DATA111 SOCI212 PSYC111 COMM312 ECON312 ECON211')
profile('LEAD', 'How do people communicate, negotiate and make decisions in organisations?',
    'BENGATE102 HCBGATE102 PSYC111 COMM111 COMM311 PSYC211 PSYC313 SOCI111 SOCI212 SOCI214 ECON314 BENGATE101 ENTR212 BUSI112 BUSI211 PHIL212 COMM213 PSYC314 PSYC315 PHIL311 COMM312 ENTR312 POLI111')
profile('ARIN', 'How can intelligent systems learn, make decisions and act on data?',
    'DISGATE101 DISGATE102 DATA111 MATH211 MATH314 COMP311 COMP312 ARIN212 MATH213 DATA312 COMP213 COMP212 MATH312 MATH214 COMP211 PHIL214 PHIL212 HCBGATE102 COGN212 COGN311 BUSI211')
profile('COMP', 'How do algorithms, data structures and networks support intelligent software?',
    'DISGATE102 ARIN212 DATA111 MATH211 MATH314 MATH213 MATH312 MATH214 DATA211 DATA212 DATA311 ARIN211 ARIN311 ARIN312 ARIN111 PHIL214 BUSI211 HCBGATE102 COGN212 COGN311')
profile('DATA', 'How do we build reliable models and interpret evidence from data?',
    'DISGATE101 DISGATE102 MATH211 MATH314 COMP311 MATH213 MATH214 ARIN212 ARIN311 ARIN111 COMP213 BENGATE102 ECON312 ARIN211 ARIN312 COMP312 SUST113 PSYC211 MATH312 DATA312 ECON111 BUSI211')
profile('MATH', 'How do mathematical models translate into computational solutions?',
    'DISGATE101 COMP311 COMP312 DATA111 ARIN311 DATA211 DATA311 COMP213 ARIN211 ARIN312 DATA312 DATA212 COMP212 COMP211 BENGATE102 ECON312 ARIN111 PHIL111 ECON111 ECON211 ECON212')
profile('DELT', 'How can coastal regions respond to flooding, pollution and land use pressures?',
    'ENSGATE101 ENSGATE201 ENVI111 ENVI112 ENVI211 ENVI212 ENVI213 ENVI311 ENVI312 SUST111 SUST315 SUST112 SUST211 ECOL111 ECOL212 ECOL311 ECOL312 SOCI215 POLI312 DATA111 COMM212 ECON311 BENGATE102')
profile('ECOL', 'How do organisms and ecosystems adapt to environmental change?',
    'ENSGATE101 ENSGATE201 SUST111 ENVI211 ENVI212 ENVI311 DELT211 DELT312 HCBGATE101 LIFE211 LIFE311 LIFE214 LIFE213 ENVI112 DATA111 ENVI213 ENVI111 COMM212 DELT311 SUST315 SUST112')
profile('ENVI', 'How do climate, soils and water shape landscapes and the choices we make about them?',
    'ENSGATE201 DELT111 DELT311 DELT312 ECOL111 ECOL212 ECOL311 ECOL312 SUST112 SUST211 SUST311 DATA111 COMM212 SOCI215 POLI312 ECOL112 ECOL211 SOCI212')
profile('SUST', 'How can societies change energy, material and land use while protecting ecosystems?',
    'ENSGATE201 ENVI111 ENVI112 ENVI211 ENVI212 ENVI311 ENVI312 DELT111 DELT211 ECOL111 ECOL212 SOCI215 POLI312 COMM212 DATA111 ENVI213 ECOL311 ECON111 BENGATE102 ECON311 SOCI212')
profile('HIST', 'How do power, conflict and cultural memory shape historical accounts?',
    'HEAM111 HEAM112 HEAM211 HEAM212 HEAM312 HEAM316 POLI111 POLI112 POLI212 POLI313 SOCI111 SOCI212 LAWJ111 PHIL111 LITR111 LITR211 MEDI111 MEDI311 MEDI312 COMM111 SOCI311 POLI311')
profile('LAWJ', 'How do rights, constitutions and international institutions constrain power?',
    'BENGATE101 POLI111 POLI112 POLI212 POLI311 POLI312 POLI313 HIST111 HIST211 HIST213 PHIL111 PHIL212 SOCI111 SOCI212 SOCI215 HEAM315 HIST311 HIST312 DELT312 COMM111 SOCI311')
profile('PHIL', 'How do theories of mind, moral judgement and political authority relate?',
    'HCBGATE102 PSYC111 COGN112 COGN212 COGN311 COGN312 ARIN111 POLI112 POLI212 GOSGATE102 LAWJ213 LAWJ312 HIST111 SOCI111 SOCI214 SOCI311 PSYC211 PHIL214 HEAM315 LITR312 POLI313')
profile('POLI', 'How do governments and international institutions respond to public problems?',
    'GOSGATE102 LAWJ111 LAWJ212 LAWJ213 LAWJ312 SOCI111 SOCI212 SOCI215 HIST111 HIST211 HIST213 POLI111 BENGATE102 ECON111 ECON311 ECON211 SOCI311 HIST312 HIST311 DATA111 PHIL212')
profile('SOCI', 'How do institutions, inequality and collective action shape social change?',
    'SOCI212 HIST111 HIST112 HIST211 POLI111 POLI112 POLI312 PSYC111 LAWJ111 GOSGATE102 LAWJ211 BENGATE102 DATA111 SOCI215 DELT312 HIST311 HIST312 MEDI111 MEDI311 POLI313 POLI311 PSYC315 LEAD311')
profile('BIOM', 'How do disease mechanisms connect to diagnosis, treatment and public health?',
    'LIFE211 LIFE212 LIFE213 LIFE214 HCBGATE102 COGN112 PSYC211 PSYC313 PSYC311 PSYC212 PSYC312 COGN212 COGN311 DATA111 PHIL212 SOCI212 PSYC314 PSYC111 DATA211 SUST113 PHIL214')
profile('LIFE', 'How do molecular and cellular processes explain health, disease and evolution?',
    'BIOM111 BIOM211 BIOM311 BIOM312 BIOM313 ECOL111 ECOL211 ECOL212 ECOL311 HCBGATE102 COGN112 LIFE214 DATA111 PSYC211 PSYC313 PSYC311 PHIL212 COGN212 COGN311 ECOL112 ENVI311 ENSGATE101')
profile('COGN', 'How does the brain support perception, language and behaviour?',
    'HCBGATE102 HCBGATE101 PSYC111 PSYC211 PSYC313 PSYC314 PSYC212 PSYC312 LIFE212 PHIL214 PHIL311 PHIL313 PHIL111 DATA111 BIOM211 PSYC311 PSYC315 COMM211 COMM111 COMM311 ARIN111 PHIL212')
profile('PSYC', 'How do brain, behaviour and social experience shape mental health across the lifespan?',
    'BENGATE102 DATA111 PSYC211 PSYC313 HCBGATE101 PHIL214 COGN112 COGN212 PHIL313 PHIL311 SOCI212 LIFE212 BIOM111 BIOM311 PHIL212 COGN311 COMM311 LEAD111 COGN312 BIOM313')
profile('COMM', 'How do language, persuasion and media influence public understanding?',
    'MEDI111 MEDI211 MEDI212 MEDI311 MEDI312 LITR111 LITR212 LITR311 LITR312 SUST111 PSYC111 SOCI111 SOCI212 LEAD111 BENGATE102 LEAD311 LEAD312 ENTR211 MEDI112 SOCI215 LITR211 PHIL212')
profile('HEAM', 'Who interprets the past through art, objects and museums?',
    'HIST111 HIST112 HIST211 HIST311 HIST312 MEDI111 MEDI112 MEDI311 MEDI312 LITR111 LITR112 LITR211 LITR311 LITR312 SOCI212 POLI111 COMM111 COMM211 COMM312 PHIL111 LAWJ111')
profile('LITR', 'How do texts travel across languages, cultures and media?',
    'MEDI111 MEDI112 MEDI211 MEDI311 MEDI312 COMM111 COMM213 COMM311 COMM312 HIST111 HIST112 HIST211 HIST311 HEAM111 HEAM211 HEAM312 HEAM316 HEAM212 SOCI212 PHIL111 MEDI212')
profile('MEDI', 'How do film and digital platforms shape public narratives?',
    'LITR111 LITR112 LITR211 LITR212 LITR312 COMM111 COMM211 COMM213 COMM311 COMM312 SOCI111 SOCI212 HIST111 HIST112 HEAM111 HEAM312 HIST311 PSYC111 COMM212 SUST111 HEAM316')

# Additional reviewed options for an already started degree. First-year
# introductions can displace autumn courses or close particular chains.
# These options expand the subsequent pool, never the original comparison.
resume = {
    'BUSI': 'DELT312 POLI312',
    'SOCI': 'LAWJ213 ARIN111 MEDI212',
    'LIFE': 'BENGATE102 ECOL312',
    'ECOL': 'ENVI312 DISGATE102 MATH314',
    'ENVI': 'DISGATE102 MATH314',
}


def complements(names):
    aliases = {c[3:]: c for c in courses if 'GATE' not in c}
    ranking = list(dict.fromkeys(aliases.get(n, n) for n in names))
    assert set(ranking) <= courses.keys()
    return ranking


def single(key, names):
    if key == 'PSYC':
        # The earlier seven-course benchmark stays frozen in catalog.original.
        # Build from the gateway through social, clinical and applied psychology.
        # Put research methods before both leadership courses and retain a genuine
        # first-year encounter with philosophy. See focus.md for the content review.
        return [
            ['HCBGATE102', 'HCBGATE101', 'DISDATA111', 'ACCPPDE101'],
            ['HCBPSYC111', 'BENGATE102', 'HCBCOGN112', 'GOSPHIL214'],
            ['HCBPSYC211', 'HCBLIFE212', 'HCBBIOM111', 'GOSPHIL313'],
            ['HCBPSYC314', 'BENLEAD211', 'GOSSOCI212', 'HCBPSYC212'],
            ['HCBPSYC311', 'HCBPSYC315', 'HCBBIOM311', 'BENLEAD311'],
            ['HCBPSYC312', 'HCBPSYC313', 'HCBCOGN212', 'GOSPHIL311'],
        ]
    ranking = complements(names)
    direct = {c for c,v in courses.items() if key in v['direct']}
    pool = direct | set(ranking) | {'ACCPPDE101'}
    while True:
        extra = {courses[c]['preq'] for c in pool} - {'NONE'} - pool
        if not extra:
            break
        pool.update(extra)
    slots = [(c,t) for c in sorted(pool) for t in courses[c]['terms']]
    rows, lo, hi = [], [], []
    def add(indices, lower, upper, minus=()):
        line = np.zeros(len(slots))
        for i in indices: line[i] += 1
        for i in minus: line[i] -= 1
        rows.append(line)
        lo.append(lower)
        hi.append(upper)
    def take(c, through=6):
        return [i for i,(k,t) in enumerate(slots) if k == c and t <= through]
    def level(c): return int(c[-3])
    for c in sorted(pool):
        add(take(c), 0, 1)
    for t in range(1,7):
        add([i for i,(_,s) in enumerate(slots) if t==s], 4, 4)
    add(take('ACCPPDE101',2),1,1)
    add([i for i,(c,t) in enumerate(slots) if level(c)==3],6,24)
    costs = []
    for i,(c,t) in enumerate(slots):
        prior = courses[c]['preq']
        if prior != 'NONE': add([i],-1,0,take(prior,t-1))
        # For these examples, prefer a grounding in proof, theory and cell biology.
        if c in ('DISCOMP311','GOSSOCI311','HCBLIFE311'):
            foundation = {'DISCOMP311':'DISARIN212','GOSSOCI311':'GOSSOCI214','HCBLIFE311':'HCBLIFE211'}[c]
            if foundation in pool:
                add([i],-1,0,take(foundation,t-1))
        if c in prep:
            add([i],-24,0,[j for k in prep[c] for j in take(k,t-1)])
        rank = -100 if c == "ENSSUST313" else 10000 if c in direct else 40-ranking.index(c) if c in ranking else 0
        # The examples prefer foundational study early. The catalogue itself
        # does not impose a blanket level rule on the first year.
        costs.append(-rank*10 - (t-4)*(level(c)-2)*8 + 1000*(t<=2 and level(c)==3)
                     + 200*(t==1 and level(c)==2) - 25*(c in direct and t<=2) + i/10000)
    sol = milp(costs,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(rows,lo,hi),options={'mip_rel_gap':0})
    if not sol.success: raise ValueError(key)
    return [sorted([c for i,(c,s) in enumerate(slots) if s==t and sol.x[i]>.5],
                   key=lambda c:(c not in direct,level(c),c)) for t in range(1,7)]

if __name__ == '__main__':
    assert profiles.keys() == data['fields'].keys()
    output = {}
    ref = academic.reference()
    for key,(question,names) in profiles.items():
        plan = single(key, names)
        academic.check_schedule(plan, ref)
        assert any(key in courses[c]['direct'] for c in sum(plan[:2], []))
        assert not any(c[-3] == '3' for c in plan[0])
        # A schedule attaining the catalogue upper bound proves feasibility.
        direct = {c for c,v in courses.items() if key in v['direct'] and v['terms']}
        selected = set(sum(plan, []))
        assert selected <= direct | set(complements(names)) | {'ACCPPDE101'} | {courses[c]['preq'] for c in selected}
        witness = [row.copy() for row in plan]
        if key in ('DELT', 'SUST'):
            assert direct - selected == {'ENSSUST313'}
            witness[0][witness[0].index('DISDATA111')] = 'ENSSUST313'
        academic.check_schedule(witness, ref)
        feasible = len(direct.intersection(sum(witness, [])))
        assert feasible == len(direct)
        prior = set()
        for row in plan:
            for c in row:
                assert c not in prep or prior.intersection(prep[c])
            prior.update(row)
        choices = complements(names + resume.get(key, '').split())
        output[key] = dict(question=question, plan=plan, available=len(direct), feasible=feasible,
                           selected=len(direct & selected), alternatives=[c for c in choices if c not in selected])
        print(key, len(direct & selected),
              ' | '.join(' '.join(c[3:] if 'GATE' not in c else c for c in term) for term in plan))
    fixtures = {k: academic.fixture(k, v['plan']) for k,v in output.items()}
    test = academic.validator(fixtures)
    assert test.returncode == 0 and test.stdout.startswith('25 canonical records pass'), test.stderr
    (site / 'starts.json').write_text(json.dumps(output,separators=(',',':'))+'\n', encoding='utf-8')
