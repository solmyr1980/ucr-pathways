"""N002 matched reviews. Never update a sealed arm or dispatch a subsequent batch."""
import argparse
import csv
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
import national as n
from national import ROOT, c, check, encode, p, read, sha

HOME=ROOT/'N002'
BATCHES=('N002','N003','N004')
ARMS=('collection','high','ultra','final')
STAGES=('comparison_ready','collected','high_locked','ultra_locked','comparison_stop')
MODELS={'collect':'Astra 6.3 High','review':'Astra 6.3 High','audit':'Astra 6.3 Ultra'}
TIMING='original_event preparation_start master_entry duration timing_rules qualification'.split()
EXTRA=dict(n.EXTRA,routes=['preparation']+TIMING)
FIND='finding_id programmes kind before correction evidence_ids decision'.split()
PAIR='change_id high_ids ultra_ids programmes verdict impact decision evidence_ids rationale verifier'.split()
FILES={k+'.csv' for k in c.FIELDS}|{'logic.json'}
MONTH=r'\d{4}-(?:0[1-9]|1[0-2])'
LEVELS=('critical','academic','evidence','scope')

def timing(r,links,legacy=False):
    c.required(r,'original_event preparation_start master_entry duration qualification')
    a,b,event=r['preparation_start'],r['master_entry'],r['original_event']
    check(a in ('unknown','na') or re.fullmatch(MONTH,a),'bad preparation month')
    check(b=='unknown' or re.fullmatch(MONTH,b),'bad master month')
    check(event in ('preparation','master','unknown'),'unlabelled intake')
    if event!='unknown':
        check(r['intake']==(a if event=='preparation' else b) and re.fullmatch(MONTH,r['intake']),'event mismatch')
    elif not legacy:
        check(r['intake']=='unstated' and b=='unknown' and a in ('unknown','na'),'unlabelled new date')
    if a not in ('unknown','na') and b!='unknown':
        check(a<b,'preparation must precede intended entry')
    check((a=='na')==(r['duration']=='na'),'duration mismatch')
    refs=c.ids(r['timing_rules'])
    check(refs<=links,'timing outside scope '+r['scope'])
    if not legacy:
        check((r['preparation']=='none')==(a=='na'),'preparation type mismatch')
        check(refs,'cite date or gap evidence')
        if a!='na' and r['depth']=='full':
            check(r['duration']=='unknown' or re.search(r'(?i)month|semester|week|year|term',r['duration']),'duration unit')

def schedules(tables,active):
    original=c.index(read(ROOT/'timing.csv'),'scope')
    check(len(original)==911,'timing census')
    links=defaultdict(set)
    for x in tables['applications']:
        links[x['scope']].add(x['rule_id'])
    fresh={'N002.'+r['scope']:r for r in active['routes']}
    for r in tables['routes']:
        s=r['scope']
        if s in fresh:
            item=fresh.pop(s)
            r.update({k:item[k] for k in TIMING})
            r['timing_rules']='|'.join('N002.'+i for i in item['timing_rules'].split('|') if i)
        else:
            r.update(original.pop(s))
        timing(r,links[s],r['batch']!='N002')
    check(not (original or fresh),'unlinked timing')

def plans(base):
    result={}
    for b in BATCHES:
        folder=ROOT/b
        rows=c.index(read(folder/'plan.csv'),'programme_id')
        provider='Universiteit Maastricht' if b=='N004' else p.UNI
        for pid,x in rows.items():
            t=x['target_id']
            check(base.groups[t]=={t} and base.members[t]==c.ids(x['row_ids']),'partial group')
            source=[base.cross[k] for k in base.members[t]]
            check({v['listing_id'] for v in source}==c.ids(x['listing_ids']),'listing mismatch')
            check(all((r['rio_code'],r['NAAM_LANG'],r['ONDERWIJSAANBIEDER_NAAM'])==
                      (x['rio_code'],x['programme_name'],provider) for r in source),'identity '+pid)
        result[b]=rows
    return result

def reserve(tables,rosters,active):
    registry=c.index(tables['register'],'review_group_id')
    used={x['programme_id'] for x in registry.values()}
    work=c.index(active['work'],'programme_id')
    for b,plan in rosters.items():
        for pid,x in plan.items():
            r=registry[x['target_id']]
            check(not r['batch'] and pid not in used,'reassigned identity')
            used.add(pid)
            w=work.get(pid,{}) if b=='N002' else {}
            r.update(batch=b,programme_id=pid,status=w.get('status','reserved'),
                     next_action=w.get('next_action','Await explicit dispatch' if b=='N002' else 'Deferred'),
                     inventory_evidence='|'.join(b+'.'+k for k in w.get('inventory_evidence','').split('|') if k))
    check(sum(not r['batch'] for r in registry.values())==785,'national queue changed')

def guard(d,logic):
    n.guard(d,logic)
    bound=defaultdict(set)
    for x in d['applications']:
        for s in c.ids(x['scopes']):
            bound[s].add(x['rule_id'])
    pending=set()
    for q in d['issues']:
        if c.ids(q['decision_effects']) & {'timing','cycle','progression'}:
            pending.update(c.ids(q['scopes']))
    done={x['programme_id'] for x in d['work'] if x['status'] in ('submitted','reviewed','reviewed_open')}
    for r in d['routes']:
        timing(r,bound[r['scope']])
        if r['depth']=='full' and r['programme_id'] in done and 'unknown' in (r['preparation_start'],r['master_entry'],r['duration']):
            check(r['scope'] in pending,'untracked timing uncertainty '+r['scope'])

def ledger(file,fields):
    with file.open(newline='') as f:
        reader=csv.DictReader(f)
        check(reader.fieldnames==fields,'wrong columns '+str(file))
        rows=list(reader)
    for row in rows:
        check(None not in row and None not in row.values(),'malformed comparison')
        c.required(row,' '.join(k for k in fields if k not in ('high_ids','ultra_ids')))
    return c.index(rows,fields[0])

def findings(folder,d):
    items=ledger(folder/'findings.csv',FIND)
    evidence=c.index(d['evidence'],'evidence_id')
    counts=defaultdict(Counter)
    for row in items.values():
        check(row['kind'] in ('omission','interpretation','evidence','scope'),'finding type')
        check(c.ids(row['evidence_ids'])<=evidence.keys(),'unlinked finding')
        for pid in c.ids(row['programmes']):
            check(pid in {v['programme_id'] for v in d['reviews']},'unreviewed finding')
            counts[pid][row['kind'] if row['kind'] in ('scope','evidence') else 'academic']+=1
    for v in d['reviews']:
        for key in ('academic','evidence','scope'):
            check(int(re.search(r'\b'+key+r'=(\d+)',v['corrections'])[1])==counts[v['programme_id']][key],'receipt and findings disagree')
    return items

def compare(pairs,arms,final):
    used={'high':set(),'ultra':set()}
    results=Counter()
    evidence=c.index(final['evidence'],'evidence_id')
    reviewers={x['reviewer'] for a in ('high','ultra') for x in arms[a][0]['reviews']}
    reviewers.update(x['collector'] for x in arms['collection'][0]['work'])
    for x in pairs.values():
        ids={a:c.ids(x[a+'_ids']) for a in used}
        common=x['verdict']=='common_miss'
        check(any(ids.values())!=common,'unmatched observation')
        for a,keys in ids.items():
            check(keys<=arms[a][2].keys() and not used[a]&keys,'duplicate or unknown finding')
            used[a].update(keys)
        programmes=set().union(*(c.ids(arms[a][2][k]['programmes']) for a in ids for k in ids[a]))
        if common:
            check(c.ids(x['programmes'])<={r['programme_id'] for r in final['work']},'unknown scope')
        else:
            check(programmes==c.ids(x['programmes']),'wrong impact scope')
        check(x['verifier'] not in reviewers,'independent adjudication required')
        check(c.ids(x['evidence_ids'])<=evidence.keys(),'uncited resolution')
        verdict=x['verdict']
        check(x['impact'] in LEVELS and verdict in ('both','high','ultra','neither','unresolved','changed_source','common_miss'),'invalid resolution')
        if verdict in ('high','both'):
            check(ids['high'],'no High detection')
        if verdict in ('ultra','both'):
            check(ids['ultra'],'no Ultra detection')
        results[verdict+'.'+x['impact']]+=1
    check(all(used[a]==arms[a][2].keys() for a in used),'unadjudicated finding')
    return dict(sorted(results.items()))

def files(arm):
    return FILES|({'findings.csv'} if arm in ('high','ultra') else {'comparison.csv'} if arm=='final' else set())

def initialise(arm):
    check(arm in ('high','ultra','final'),'unknown arm')
    dest=HOME/arm
    check(not dest.exists(),'workspace already exists')
    source=HOME/('high' if arm=='final' else 'collection')
    dest.mkdir()
    for f in FILES:
        shutil.copyfile(source/f,dest/f)
    name,fields=('comparison',PAIR) if arm=='final' else ('findings',FIND)
    (dest/(name+'.csv')).write_text(','.join(fields)+'\n')

def load(arm,roster,stage,preview=False):
    path=HOME/arm
    check({x.name for x in path.iterdir()}==files(arm),'unexpected files in '+arm)
    d={k:c.rows(k,path,EXTRA.get(k,())) for k in c.FIELDS}
    logic=json.loads((path/'logic.json').read_text())
    guard(d,logic)
    sig=c.evaluate(d,roster,logic,stage,preview,p.TOPICS,p.UNI)
    items=findings(path,d) if arm in ('high','ultra') and stage=='five_stop' else {}
    return d,logic,items,sig

def independent(arms):
    if not arms:
        return
    names=set()
    baseline=arms['collection'][0]
    def owners(d):
        return {r['programme_id']:r['collector'] for r in d['work']}
    def collect(d):
        return [r for r in d['metrics'] if r['session']=='collect']
    for arm in ('high','ultra','final'):
        if arm not in arms:
            continue
        d=arms[arm][0]
        check(owners(d)==owners(baseline) and collect(d)==collect(baseline),'collection attribution changed')
        if arm!='final':
            people={r['reviewer'] for r in d['reviews']}
            check(not people&names,'reviewer reused')
            names.update(people)

def advance(prior,stage):
    i=STAGES.index(prior)
    check(i<len(ARMS) and stage in (STAGES[i+1],'pause'),'invalid comparison transition')

def configuration():
    return sha(encode({k:sha((ROOT/k).read_bytes()) for k in
        ['timing.csv','N002/Comparison.md',*(b+'/plan.csv' for b in BATCHES)]}))

def main(m,archive_test=None):
    if not __debug__:
        raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--export',type=Path)
    action=ap.add_mutually_exclusive_group()
    action.add_argument('--preview',action='store_true')
    action.add_argument('--begin',choices=ARMS[1:])
    action.add_argument('--seal',choices=STAGES[1:]+('pause',))
    ap.add_argument('--reason',default='')
    frozen=archive_test is not None
    args=ap.parse_args([] if frozen else None)
    if frozen:
        args.test=archive_test
    prior=json.loads(((n.HERE/'N002-stop.json') if frozen else m.H).read_text())
    config=configuration()
    check(prior['configuration']==config,'changed plans, timing or comparison protocol')
    old=prior.get('resume_from',prior['stage'])
    i=STAGES.index(old)
    if args.seal:
        advance(old,args.seal)
        check(args.reason.strip(),'missing checkpoint reason')
    stage=args.seal or prior['stage']
    work=args.preview or args.seal or stage=='pause'
    check(not work or i<len(ARMS),'comparison already stopped')
    if args.begin:
        check(i in (1,2,3) and ARMS[i]==args.begin and prior['stage']!='pause','wrong arm')
    expected=set(ARMS[:max(1,i+int(bool(work)))])
    check({x.name for x in HOME.iterdir()}==expected|{'plan.csv','Comparison.md'},'unexpected arm or file')
    rosters=plans(m.cat.Baseline())
    arms={}
    hashes={}
    for j in range(len(expected)):
        arm=ARMS[j]
        sealed=j<i or (args.seal and stage!='pause')
        state=('five_review' if j==0 else 'five_stop') if sealed else ('pause' if work else 'five_ready')
        hashes[arm]=p.digest(HOME/arm)
        if j<i:
            check(prior['snapshots'][arm]==hashes[arm],'sealed snapshot changed '+arm)
        arms[arm]=load(arm,rosters['N002'],state,args.preview and j==i)
    if args.preview:
        print(json.dumps(arms[ARMS[i]][3],indent=2))
        return
    independent({a:v for a,v in arms.items() if stage!='pause' or a!=ARMS[i]})
    results={}
    if stage=='comparison_stop':
        results=compare(ledger(HOME/'final/comparison.csv',PAIR),arms,arms['final'][0])
    # The published national view uses the submission until adjudication finishes.
    active=arms['final' if stage=='comparison_stop' else 'collection']
    tables,logic,archive=n.archive(m,args.test,active[:2])
    schedules(tables,active[0])
    reserve(tables,rosters,active[0])
    if args.test:
        from comparison_tests import run
        run(rosters['N002'],tables)
    result=dict(batch='N002',stage=stage,reason=args.reason if args.seal else prior['reason'],
                required_models=MODELS,programme_ids=list(rosters['N002']),deferred=['N003','N004'],
                baseline_groups=831,baseline_targets=1549,population_complete=False,
                register_status=dict(Counter(x['status'] for x in tables['register'])),
                next_dispatch={'comparison_ready':'collect','collected':'review','high_locked':'audit'}.get(stage),
                configuration=config,archive=archive,snapshots=hashes,adjudication=results)
    if stage=='pause':
        result['resume_from']=old
    result['data_sha256']=sha(encode([result,tables,logic]))
    if not args.seal:
        check(prior==result,'checkpoint mismatch')
    if frozen:
        check(result['data_sha256']=='8ae66c8abe38fec281527db9ab38ccfb79db2316e2f119f118a66bc765b2d260','N002 changed')
        return tables,logic,result
    if args.begin:
        initialise(args.begin)
        return
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        for key,rows in tables.items():
            path=args.export/(key+'.csv')
            p.write(path,rows)
            check(read(path)==rows,'round trip '+key)
        (args.export/'logic.json').write_text(json.dumps(logic,indent=2,ensure_ascii=False)+'\n')
    if args.seal:
        tmp=m.H.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n')
        tmp.replace(m.H)
    print(json.dumps(result,indent=2))
