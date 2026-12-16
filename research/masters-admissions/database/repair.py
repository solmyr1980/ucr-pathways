"""Current admissions view over the immutable N004 checkpoint and residual audit."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / 'audit/residual-01'
PINS = {
    'comparison/discrepancies.csv':'438dd03d8df42e9a757eeb85ebb8fda4d0fe7a9f8f6ba059485156398fddd7b0',
    'blind/routes.csv':'5259c10905e671732c26eb0f34f84bb157177fb1eeccae7f35190e32df829867',
    'blind/evidence.csv':'a10f59e96959e67b5add761926575b593c0a1f3e5c60095a3c68acfe827b9b02',
}
# Stage, affected decision, subject. The ledger supplies the complete predicates.
META = {
 'VT002': ('entry','preparation','Opportunity to remedy an attainable shortfall'),
 'VT005': ('application','test|proof','Code coverage and English exemption grounds'),
 'VT008': ('entry','preparation','Feasibility of required preparation'),
 'VT009': ('entry','route|progression','AI Engineering track and preparation'),
 'VT010': ('entry','curriculum','Recommended engineering background'),
 'VT035': ('application','proof','Verification of disputed language evidence'),
 'VT037': ('progression','progression','Limits on reductions by exemption'),
 'VT039': ('entry','preparation','CIS course enrolment restrictions'),
 'VT041': ('remedy','progression','Assessment disruption beyond the student’s control'),
 'VT075': ('remedy','progression','Individual examination adjustments'),
 'VT076': ('remedy','progression','Qualifying dual career status'),
 'VT077': ('remedy','progression','Individual dual career study plan'),
}
AI = {'R79-A','R79-EA','R79-HA','R79-PA','R79-MA'}

def require(test, reason):
    if not test:
        raise ValueError(reason)

def digest(value):
    return hashlib.sha256(value).hexdigest()

def fingerprint(obj):
    return digest(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode())

def load(name):
    path = AUDIT / name
    require(digest(path.read_bytes()) == PINS[name], 'Audit source changed '+name)
    with path.open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))

def apply(t):
    from screening import screen
    screen(t)
    ledger = load('comparison/discrepancies.csv')
    changes = [r for r in ledger if r['kind']=='baseline omission' and r['verdict']=='confirmed']
    require(len(changes)==12 and {r['discrepancy_id'] for r in changes}==set(META),'Incomplete correction ledger')
    from screening import overlaps
    overlaps(t,changes)
    blind = {r['route_id']:r for r in load('blind/routes.csv')}
    sources = {r['evidence_id']:r for r in load('blind/evidence.csv')}
    routes = {r['scope']:r for r in t['routes']}
    example = next(r for r in routes.values() if r['programme_id']=='MA-79')
    t['audit_context'] = []
    t['audit_links'] = []
    t['audit_limits'] = [r for r in ledger if r['verdict']=='provisional']
    require(len(t['audit_limits'])==5,'Unresolved decisions lost')
    def add(table, **values):
        require(values.keys() <= t[table][0].keys(), 'Unexpected fields '+table)
        t[table].append({k:values.get(k,'') for k in t[table][0]})
    used = set()
    for x in changes:
        key = x['discrepancy_id']
        rid = 'RA1.'+key
        stage,effects,subject = META[key]
        urls = x['official_url'].split('|')
        ids = []
        for i,url in enumerate(urls):
            eid = rid+'.'+str(i+1)
            ids.append(eid)
            add('evidence',evidence_id=eid,url=url,locator=x['locator'],checked_on=x['accessed_on'],
                cycle=x['cycle'],selector=key,fact='Joint evidence for '+key+'. Read the combined locator before attribution.',batch='RA1')
        add('provenance',rule_id=rid,original=key,evidence_ids='|'.join(ids),
            scope_basis=x['affected_routes'],source_hash=fingerprint(x))
        add('rules',batch='RA1',rule_id=rid,condition_id=key,subject=subject,stage=stage,
            academic_clause=x['revised_advice'],applies_if=x['applicant_relevance'],
            condition_type='recommended' if key=='VT010' else 'information' if key=='VT009' else 'conditional_outcome',
            cycle_basis=x['cycle'],assessment='explicit',evidence_state='stated',verified_on=x['accessed_on'],
            source_url=urls[0],source_section=x['locator'],source_ids=rid,
            planning_role={'application':'evidence','remedy':'progression'}.get(stage,stage),
            decision_effect=x['hold'])
        add('consequences',batch='RA1',kind='rule',local_id=key,level=x['level'],basis=x['separating_case'])
        for ref in x['affected_routes'].split('|'):
            if ref.startswith('N003:routes:'):
                scope = 'N003.'+ref.split(':')[-1]
                require(routes[scope]['programme_id'] in {'MA-78','MA-79'},'Wrong programme')
            else:
                local = ref.removeprefix('routes:')
                b = blind[local]
                scope = 'RA1.'+local
                if local not in used:
                    used.add(local)
                    t['audit_context'].append(dict(scope=scope,**b))
                    if local in AI:
                        add('routes',scope=scope,batch='RA1',depth='boundary',programme_id=b['programme_id'],
                            university=example['university'],programme_name=example['programme_name'],
                            rio_code=example['rio_code'],specialisation=b['track'],intake='2027-09',
                            route_id=local,route_name=b['stage'],applicant_scope=b['applicant'],
                            route_outcome='individual_assessment',basis='RA1.VT009.1',restriction=b['rationale'],
                            master_entry='2027-09',qualification=b['disposition'])
            t['audit_links'].append(dict(rule_id=rid,scope=scope,original_ref=ref,limit=x['hold']))
            if scope in routes or scope[4:] in AI:
                add('applications',scope=scope,rule_id=rid)
                if key not in {'VT002','VT010','VT041'}:
                    add('holds',scope=scope,rule_id=rid,issue_id=rid+'.limit',decision_effects=effects)
        if key not in {'VT002','VT010','VT041'}:
            add('issues',issue_id=rid+'.limit',question=subject+' — '+x['hold'],decision_effects=effects,
                consequence=x['hold'],trigger='Before reliance or revised authority for '+x['cycle'],
                owner='RA1',next_action='Check '+x['locator'])
            add('consequences',batch='RA1',kind='issue',local_id=key+'.limit',level=x['level'],basis=x['hold'])
    t['audit_sources'] = [sources[k] for k in sorted({i for r in t['audit_context'] for i in r['evidence_ids'].split('|')})]
    for r in t['register']:
        if r['programme_id'] in {'MA-78','MA-79'}:
            r['next_action'] += ' Apply RA1 additions and limits. Check audit_links and audit_limits before advice.'
    validate(t,changes)
    current = fingerprint(t)
    require(current=='49c9e2c10ccaa704f2514d4adddbf7beadc8598d774bf6f607f374be7513ba9a',
            'Current projection differs from the accepted repair. Inspect before revising the pin.')
    return current

def validate(t,changes):
    pairs = {(r['rule_id'],r['scope']) for r in t['applications']}
    keys = {r['scope'] for r in t['routes']}
    for table,k in [('routes','scope'),('rules','rule_id'),('issues','issue_id'),('evidence','evidence_id')]:
        require(len(t[table])==len({r[k] for r in t[table]}),'Duplicate '+table)
    require(len(pairs)==len(t['applications']),'Duplicate application')
    expected = {('RA1.'+x['discrepancy_id'],s) for x in changes for s in x['affected_routes'].split('|')}
    links = t['audit_links']
    require(len(links)==len(expected) and {(r['rule_id'],r['original_ref']) for r in links}==expected,'Lost audit binding')
    require({p for p in pairs if p[0].startswith('RA1.')}==
            {(r['rule_id'],r['scope']) for r in links if r['scope'] in keys},'Bad correction scope')
    require({s for k,s in pairs if k=='RA1.VT010'}=={'RA1.'+k for k in AI-{'R79-MA'}},'Track advice leaked')
    require(all((r['rule_id'],r['scope']) in pairs for r in t['holds'] if r['rule_id'].startswith('RA1.')),'Orphan limit')

def tests(t):
    import coverage_gate
    coverage_gate.tests()
    changes = [r for r in load('comparison/discrepancies.csv') if r['kind']=='baseline omission']
    for x in changes:
        incomplete = dict(t,audit_links=[r for r in t['audit_links'] if r['rule_id']!='RA1.'+x['discrepancy_id']])
        try:
            validate(incomplete,changes)
        except ValueError:
            continue
        raise AssertionError('Missing correction passed')
    require(Counter(x['level'] for x in changes)=={'A':1,'B':7,'C':4},'Changed levels')
    require(len(t['audit_links'])==298 and sum(r['rule_id'].startswith('RA1.') for r in t['applications'])==244,
            'Incorrect binding counts')
    # Replay every host omission from the reviewed record against the separate recovery index.
    with (ROOT/'production/N004/review/findings.csv').open() as f:
        host = {x['finding_id'] for x in csv.DictReader(f) if x['kind']=='omission' and x['finding_id'].startswith('V82.f')}
    report = (AUDIT/'comparison/report.md').read_text()
    recovery = dict(re.findall(r'^\| (V82\.f\w+) \| [ABC] \| \d+ \| (missed|partial|full) ',report,re.M))
    require(host==set(recovery) and Counter(recovery.values())=={'missed':22,'partial':1},'Host baseline changed')
    print('Residual repair, route coverage and host recovery checks passed')
