"""Offline replay of signed history and two explicitly bounded Ultra batches."""
import argparse
import csv
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
import comparison as old
from comparison import ROOT, c, check, encode, p, read, sha

BATCHES=('N003','N004')
UNIVERSITY={'N003':'Tilburg University','N004':'Maastricht University'}
STEPS=[(b,role) for b in BATCHES for role in ('collection','review')]
STAGES=('N003_ready','N003_collected','N003_reviewed','N004_collected','production_stop')
EXTRA={k:v+(['level'] if k in ('rules','issues') else []) for k,v in old.EXTRA.items()}
CHECKS='programme_id faculty_checker faculty_check pathway_checker pathway_check challenger challenge disposition evidence_ids'.split()
FIND=old.FIND+['level','verifier']
LEVELS={'A','B','C'}
MODEL='Astra 6.3 Ultra'
PIN='a2f9e1ae52e3d83da834ec412f8247594e992331e688a74a523952c14932cf57'

def annotate(tables):
    path=ROOT/'N002-levels.csv'
    check(sha(path.read_bytes())==PIN,'changed N002 annotations')
    labels=read(path)
    items={(x['kind'],x['local_id']):x for x in labels}
    check(len(labels)==len(items)==638,'annotation count')
    for kind in ('rule','issue'):
        for row in tables[kind+'s']:
            batch,key=row[kind+'_id'].split('.',1)
            if batch=='N002':
                check(items.pop((kind,key))['level'] in LEVELS,'unclassified N002 decision')
    for x in read(ROOT/'N002/final/comparison.csv'):
        level=items.pop(('change',x['change_id']))['level']
        check(level in LEVELS if x['impact'] in ('critical','academic') else not level,'bad change level')
    check(not items,'unlinked N002 annotation')
    tables['consequences']=[dict(batch='N002',**x) for x in labels]

def extra_rows(folder,name,header):
    path=folder/(name+'.csv')
    with path.open(newline='') as f:
        reader=csv.DictReader(f)
        check(reader.fieldnames==header,'wrong columns '+name)
        rows=list(reader)
    for x in rows:
        check(None not in x and None not in x.values(),'malformed '+name)
        c.required(x,' '.join(k for k in header if k!='level'))
        check(not p.old.BLOCK.search(str(x)),'nonacademic material in '+name)
    return c.index(rows,header[0])

def programme_content(d):
    """Compare each programme without counting a shared rule's extra destinations as local edits."""
    out=defaultdict(set)
    owners={r['scope']:r['programme_id'] for r in d['routes']}
    rules=c.index(d['rules'],'rule_id')
    for r in d['routes']:
        out[r['programme_id']].add(sha(encode(r)))
    for table in ('applications','issues'):
        for x in d[table]:
            item={k:v for k,v in x.items() if k!='scopes'}
            if table=='applications':
                item['rule']=rules[x['rule_id']]
            h=sha(encode(item))
            for scope in c.ids(x['scopes']):
                out[owners[scope]].add((scope,h))
    return out

def quality(d,checks,findings,submitted=None):
    review=submitted is not None
    work=c.index(d['work'],'programme_id')
    receipts=c.index(d['reviews'],'programme_id')
    evidence=c.index(d['evidence'],'evidence_id')
    check(checks.keys()==work.keys(),'missing specialist check')
    check(all(x['status']!='incomplete' for x in work.values()),'incomplete work requires pause')
    people=set()
    used=defaultdict(set)
    owner={x['scope']:x['programme_id'] for x in d['routes']}
    for x in d['applications']:
        for s in c.ids(x['scopes']):
            used[owner[s]].update(c.ids(x['evidence_ids']))
    for pid,x in checks.items():
        principal=receipts[pid]['reviewer'] if review else work[pid]['collector']
        team={principal,x['faculty_checker'],x['pathway_checker'],x['challenger']}
        check(len(team)==4,'insufficient independent roles '+pid)
        people.update(team)
        check(x['disposition']=='verified','unverified specialist work')
        check(c.ids(x['evidence_ids'])<=used[pid]|c.ids(work[pid]['inventory_evidence']),'unlinked specialist evidence')
    phase='review' if review else 'collect'
    wall=next(x for x in d['metrics'] if x['session']==phase and x['unit']=='wall')
    check(float(wall['agents'])>=4 and float(wall['source_visits'])>0,'parallel source checks missing')
    if not review:
        check(not findings,'premature findings')
        return people
    before,collectors=submitted
    check({x['programme_id']:x['collector'] for x in before['work']}=={k:v['collector'] for k,v in work.items()},'changed attribution')
    check(before['metrics']==[x for x in d['metrics'] if x['session']=='collect'],'changed workload')
    counts=defaultdict(Counter)
    for x in findings.values():
        k=x['kind']
        check(k in ('omission','interpretation','evidence','scope'),'bad finding')
        academic=k in ('omission','interpretation')
        check(x['level'] in LEVELS if academic else not x['level'],'missing or spurious level')
        check(c.ids(x['evidence_ids'])<=evidence.keys(),'unlinked finding')
        people.add(x['verifier'])
        for pid in c.ids(x['programmes']):
            check(pid in receipts and receipts[pid]['reviewer']!=x['verifier'],'unverified correction')
            check(c.ids(x['evidence_ids']) & (used[pid]|c.ids(work[pid]['inventory_evidence'])),'finding outside programme')
            counts[pid]['academic' if academic else k]+=1
    check(not people&collectors,'collection and review overlap')
    original,current=programme_content(before),programme_content(d)
    for pid,v in receipts.items():
        check(original[pid]==current[pid] or counts[pid],'changed programme without a finding '+pid)
        for key in ('academic','evidence','scope'):
            check(int(re.search(r'\b'+key+r'=(\d+)',v['corrections'])[1])==counts[pid][key],'incorrect findings count '+pid)
    return people

def load(folder,b,plan,stage,submitted=None,preview=False):
    check({x.name for x in folder.iterdir()}==old.FILES|{'checks.csv','findings.csv'},'unexpected files '+str(folder))
    d={k:c.rows(k,folder,EXTRA.get(k,())) for k in c.FIELDS}
    logic=json.loads((folder/'logic.json').read_text())
    checks=extra_rows(folder,'checks',CHECKS)
    findings=extra_rows(folder,'findings',FIND)
    for r in d['rules']+d['issues']:
        check(r['level'] in LEVELS,'missing A/B/C')
    for q in d['issues']:
        check(q['level']!='C' or 'curriculum' not in c.ids(q['decision_effects']),'course decision labelled C')
    old.guard(d,logic)
    sig=c.evaluate(d,plan,logic,stage,preview,p.TOPICS,UNIVERSITY[b])
    if stage=='five_ready':
        check(not (checks or findings),'premature work')
    team=quality(d,checks,findings,submitted) if stage in ('five_review','five_stop') else set()
    return d,logic,findings,team,sig

def append_batch(tables,logic,b,snapshot):
    d,expressions,findings=snapshot[:3]
    logic[b]=expressions
    prefix=b+'.'
    def qualify(keys):
        return '|'.join(prefix+k for k in keys.split('|') if k)
    def add(name,source,**extra):
        tables[name].append({k:(source|extra)[k] for k in tables[name][0]})
    def tag(kind,key,x,basis):
        tables['consequences'].append(dict(batch=b,kind=kind,local_id=key,level=x['level'],basis=basis))
    register={r['programme_id']:r for r in tables['register'] if r['batch']==b}
    for x in d['work']:
        register[x['programme_id']].update(status=x['status'],inventory_evidence=qualify(x['inventory_evidence']),next_action=x['next_action'])
    for x in d['routes']:
        add('routes',x,batch=b,scope=prefix+x['scope'],basis=prefix+x['basis'],timing_rules=qualify(x['timing_rules']))
    for x in d['evidence']:
        add('evidence',x,batch=b,evidence_id=prefix+x['evidence_id'])
    apps=c.index(d['applications'],'rule_id')
    for x in d['rules']:
        k=x['rule_id']
        a=apps[k]
        tag('rule',k,x,x['decision_effect'])
        add('rules',x,batch=b,rule_id=prefix+k,academic_clause=x['source_rule'],source_ids=prefix+k)
        add('provenance',a,rule_id=prefix+k,original=prefix+k,evidence_ids=qualify(a['evidence_ids']),source_hash=sha(encode(x)))
        for s in sorted(c.ids(a['scopes'])):
            add('applications',{},rule_id=prefix+k,scope=prefix+s)
    for x in d['issues']:
        key=prefix+x['issue_id']
        tag('issue',x['issue_id'],x,x['consequence'])
        alt=json.loads(x['readings']) if x['readings'] else None
        if alt:
            alt['scope']=qualify(alt['scope'])
            alt['facts']={k:prefix+v for k,v in alt['facts'].items()}
        add('issues',x,issue_id=key,primary='',readings=json.dumps(alt) if alt else '')
        for s in sorted(c.ids(x['scopes'])):
            for k in sorted(c.ids(x['rule_ids'])):
                add('holds',x,issue_id=key,rule_id=prefix+k,scope=prefix+s)
    for k,x in findings.items():
        tag('change',k,x,x['decision'])
    for table,key in [('routes','scope'),('rules','rule_id'),('issues','issue_id'),('evidence','evidence_id')]:
        c.index(tables[table],key)

def begin(folder):
    check(not folder.exists(),'review already initialised')
    shutil.copytree(folder.parent/'collection',folder)
    file=folder/'checks.csv'
    file.write_text(','.join(CHECKS)+'\n')

def main(m):
    if not __debug__:
        raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--export',type=Path)
    action=ap.add_mutually_exclusive_group()
    action.add_argument('--preview',action='store_true')
    action.add_argument('--begin',choices=['review'])
    action.add_argument('--seal',choices=STAGES[1:]+('pause',))
    ap.add_argument('--reason',default='')
    args=ap.parse_args()
    prior=json.loads(m.H.read_text())
    i=STAGES.index(prior.get('resume_from',prior['stage']))
    if args.seal or args.preview:
        check(i<len(STEPS),'no further dispatch')
    if args.seal:
        check(args.seal in (STAGES[i+1],'pause') and args.reason.strip(),'invalid transition or missing reason')
    if args.begin:
        check(i in (1,3) and prior['stage']!='pause','no review to initialise')
    stage=args.seal or prior['stage']
    paused=stage=='pause'
    finished=i+int(bool(args.seal and not paused))
    rosters=old.plans(m.cat.Baseline())
    hashes={}
    active={}
    summaries={}
    for b in BATCHES:
        folder=ROOT/b
        review_index=STEPS.index((b,'review'))
        review=review_index<finished or (review_index==i and (paused or args.preview))
        check({x.name for x in folder.iterdir()}=={'plan.csv','collection'}|({'review'} if review else set()),'wrong working directory '+b)
        for role in ('collection','review') if review else ('collection',):
            j=STEPS.index((b,role))
            name=b+'/'+role
            hashes[name]=p.digest(folder/role)
            if j<i or j>i:
                check(hashes[name]==prior['snapshots'][name],'changed sealed or reserved data '+name)
            state=('five_review' if role=='collection' else 'five_stop') if j<finished else (
                'pause' if j==i and (paused or args.preview) else 'five_ready')
            submitted=(active[b][0],active[b][3]) if role=='review' else None
            snap=load(folder/role,b,rosters[b],state,submitted,args.preview and j==i)
            if args.preview and j==i:
                print(json.dumps(snap[4],indent=2))
                return
            if j<finished:
                active[b]=snap
                summaries[name]=dict(status=dict(Counter(x['status'] for x in snap[0]['work'])),
                    full=sum(x['depth']=='full' for x in snap[0]['routes']),issues=len(snap[0]['issues']),
                    findings=dict(Counter(x['level'] or x['kind'] for x in snap[2].values())))
    tables,logic,archive=old.main(m,args.test)
    annotate(tables)
    for b,snap in active.items():
        append_batch(tables,logic,b,snap)
    if args.test:
        from production_tests import run
        run(rosters,tables)
    result=dict(stage=stage,reason=args.reason if args.seal else prior['reason'],required_model=MODEL,
        archive=archive['data_sha256'],levels=PIN,snapshots=hashes,completed=summaries,
        roster={b:list(rosters[b]) for b in BATCHES},baseline_groups=831,baseline_targets=1549,population_complete=False,
        register_status=dict(Counter(x['status'] for x in tables['register'])),
        next_dispatch=None if paused or finished==4 else '/'.join(STEPS[finished]))
    if paused:
        result['resume_from']=STAGES[i]
    result['data_sha256']=sha(encode([result,tables,logic]))
    if not args.seal:
        check(prior==result,'checkpoint mismatch')
    if args.begin:
        begin(ROOT/STEPS[i][0]/'review')
        return
    if stage=="production_stop" and m.H == Path(__file__).resolve().with_name("handover.json"):
        import repair
        print("RA1 view SHA256",repair.apply(tables))
        if args.test: repair.tests(tables)
        import reconciliation
        print("Current view SHA256",reconciliation.apply(tables))
        if args.test: reconciliation.tests(tables)
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        for key,rows in tables.items():
            dest=args.export/(key+'.csv')
            p.write(dest,rows)
            check(read(dest)==rows,'round trip '+key)
        (args.export/'logic.json').write_text(json.dumps(logic,indent=2,ensure_ascii=False)+'\n')
    if args.seal:
        tmp=m.H.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n')
        tmp.replace(m.H)
    print(json.dumps(result,indent=2))
