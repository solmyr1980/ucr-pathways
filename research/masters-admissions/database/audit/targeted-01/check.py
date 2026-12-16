"""Reproduce the targeted evidence and coverage diagnostics without changing production."""
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import json
import re
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DB = HERE.parents[1]
sys.path.insert(0, str(DB))
from coverage_gate import HOST, TESTS, tests

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write(path, fields, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields.split(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def check(ok, label):
    if not ok:
        raise ValueError(label)

def manifest(name):
    for line in (HERE/name).read_text().splitlines():
        digest, filename = line.split('  ',1)
        check(sha256((HERE/filename).read_bytes()).hexdigest()==digest,filename)

def main(export, out):
    tests()
    manifest('inventories.sha256')
    if (HERE/'sources.sha256').exists():
        manifest('sources.sha256')
    h=DB/'handover.json'
    check(sha256(h.read_bytes()).hexdigest()=='fde63cfa07ccc27b0483466d7cab1163be23bb87259b5e10b389e50a96a85b2f','Handover changed')
    check(json.loads(h.read_text())['next_dispatch'] is None,'Active dispatch')
    routes={r['scope']:r for r in read(export/'routes.csv')}
    groups={r['programme_id'] for r in routes.values()}
    check(len(routes)==1861 and len(groups)==45 and 'MA-56' not in groups,'Unexpected population')
    for name in ['shared','reviewlocal']:
        inv=read(HERE/'inventories'/(name+'-inventory.csv'))
        scopes=[r['scope'] for r in inv if r['direction']=='local']
        check(len(scopes)==len(routes) and set(scopes)==set(routes),name)
    check(len(read(export/'audit_limits.csv'))==5,'Provisional findings changed')
    check(len(read(export/'audit_links.csv'))==298,'Prior audit changed')
    findings=read(DB/'production/N004/review/findings.csv')
    check(sum(r['finding_id'].startswith('V82.f') and r['kind']=='omission' for r in findings)==23,'ESST baseline')
    records={}
    labels={}
    counts=Counter()
    by_test=defaultdict(set)
    citations=set()
    for path in sorted((HERE/'records').glob('*.csv')):
        role='review' if 'review' in path.stem else 'collection'
        for r in read(path):
            k=r['id']
            check(None not in r and all(r.values()) or (None not in r and all(v for a,v in r.items() if a not in ['advice_withheld','trigger'])),k)
            check(k not in records and r['level'] in {'A','B','C'},k)
            check(r['test'] in set(TESTS)|set(HOST) and r['checked_on']=='2026-12-16',k)
            check(bool(r['advice_withheld'])==bool(r['trigger']),k)
            check(urlsplit(r['url']).scheme in ('https','http') and urlsplit(r['url']).hostname,k)
            check(set(r['programmes'].split('|'))<=groups,k)
            records[k]=r
            labels[k]=role
            counts[role,r['level']]+=1
            citations.add(r['url'])
            for p in r['programmes'].split('|'):
                by_test[p,r['test'],role].add(k)
    print('Observations by role and initial consequence',sorted(counts.items()))
    print('Distinct cited URLs including retrieval attempts',len(citations))
    out.mkdir(parents=True,exist_ok=False)
    grid=[]
    for p in sorted(groups):
        for test in list(TESTS)+HOST:
            left,right=['|'.join(sorted(by_test[p,test,role])) for role in ['collection','review']]
            grid.append(dict(programme=p,test=test,collection=left,review=right))
    write(out/'index.csv','programme test collection review',grid)
    print('Index only, not a count of matched decisions:', Counter((bool(r['collection']),bool(r['review'])) for r in grid))
    linked=set()
    coverage=Counter()
    # These are explicit contrasts. They cannot supply direct evidence on the target.
    context={'BUas Tilburg destination lists':{'RL099','RL100','RLS013'},
             'TLS remedy and re-entry':{'RLS001'},
             'TSB individual and standard programmes':{'RLS001'},
             'Teacher preparation':{'RLS001'},
             'UM research destinations':{'RL034'}}
    for file in [HERE/'comparisons.csv',*sorted(HERE.glob('*-reconciliation.csv'))]:
        for r in read(file):
            check(r['level'] in 'ABC' and set(r['programmes'].split('|'))<=groups,r['case'])
            check(r['status'] and r['conclusion'] and r['test_or_recheck'],r['case'])
            coverage[file.name]+=1
            for role in ['collection','review']:
                for k in filter(None,r[role].split('|')):
                    linked.add(k)
                    check(labels.get(k)==role,(r['case'],k,role))
                    check(k in context.get(r['case'],set()) or set(r['programmes'].split('|')) & set(records[k]['programmes'].split('|')),(k,r['case']))
    print('Comparison rows, overlapping',dict(coverage))
    gaps=[dict(id=k,role=labels[k],**{a:records[k][a] for a in ('programmes','provider','direction','test','level')}) for k in sorted(records.keys()-linked)]
    write(out/'unlinked.csv','id role programmes provider direction test level',gaps)
    check((HERE/'unlinked.csv').read_bytes()==(out/'unlinked.csv').read_bytes(),'Unlinked table drift')
    print('Outside explicit comparisons',len(gaps))
    historical={r['finding_id']:r['level'] for r in findings if r['finding_id'].startswith('V82.f') and r['kind']=='omission'}
    prior={r['rule_id'][4:] for r in read(export/'applications.csv') if r['rule_id'].startswith('RA1.')}
    recovery=read(HERE/'recovery.csv')
    check(len(recovery)==35 and {r['finding'] for r in recovery}==prior|historical.keys(),'Historical coverage')
    for r in recovery:
        check(historical.get(r['finding'],r['level'])==r['level'],r['finding'])
        for k in filter(None,r['review'].split('|')):
            check(labels.get(k)=='review',k)
    print('Recovery',Counter((r['level'],r['review_recovery']) for r in recovery))
    from work import build
    build(out, routes, records, labels, read(export/'course_checks.csv'),read(export/'applications.csv'))

    if (HERE/'course_access.csv').exists():
        check((HERE/'course_access.csv').read_bytes()==(out/'course_access.csv').read_bytes(),'Course table drift')
    tables=[]
    for role in ['collection','review']:
        d=out/role
        rows=read(d/'decisions.csv')
        apps={(s,r['rule_id']):r['evidence_ids'] for r in read(d/'applications.csv') for s in r['scopes'].split('|')}
        holds={(s,k,r['issue_id']) for r in read(d/'issues.csv') for s in r['scopes'].split('|') for k in r['rule_ids'].split('|') if r['trigger'] and r['consequence']}
        bound=set()
        for row in rows:
            scope=row['scope']
            check(apps[scope,row['rule_id']]==row['evidence_ids'],scope)
            if row['outcome']=='held':
                check((scope,row['rule_id'],row['issue_id']) in holds,scope)
            bound.add(tuple(row[k] for k in ['scope','provider','direction','cohort','test','outcome','reason']))
        check(len(bound)==len(rows),'Duplicate determination')
        tables.append(bound)
    check(tables[0]==tables[1],'Different synthesis mappings')
    mapped={(s,t) for s,p,d,c,t,o,reason in tables[0] if d=='local'}
    old={(r['scope'],r['rule_id'][4:]) for r in read(export/'applications.csv') if r['rule_id'].startswith('RA1.')}
    print('Historical links without a scoped synthesis:',sorted(old-mapped))
    print('Investigated paired tests by outcome',Counter(r[5] for r in tables[0]))
    check(old-mapped=={('N003.C78.ciS27','VT039')},'Unexpected historical binding gaps')

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
