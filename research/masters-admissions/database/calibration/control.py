"""Five-target pilot only. Reuse the original rule validator on the expanded joins."""
import argparse,csv,json,sys,re,math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from calibration.rebuild import HERE,DB,read,verify,encode,sha,check,freeze
from validate import validate,check_url
from common import rid,digest,extract
P=DB/'pilot'
PIN='eb9b7db1d98066f7298cfa780c1d991715f6d1985d1fbe8a9aa445a64628abf0'
TOPICS='identity entry academics logic proof language selection timing progression'.split()
STAGES=['five_ready','five_review','five_stop','pause']
FIELDS={
 'routes':list(read(HERE/'routes.csv')[0])+['basis','restriction'],
 'rules':list(read(HERE/'rules.csv')[0]),
 'applications':'rule_id scopes evidence_ids scope_basis'.split(),
 'evidence':'evidence_id url locator checked_on cycle selector fact prior_ref'.split(),
 'coverage':'scopes topic outcome rule_ids evidence_ids note'.split(),
 'issues':'issue_id scopes rule_ids question consequence trigger owner next_action'.split(),
 'work':'programme_id status collector checked_on inventory_evidence catalogue_result next_action'.split(),
 'reviews':'programme_id reviewer checked_on inventory_check offline_pass near_miss uncertainty source_check corrections decision fingerprint'.split(),
 'metrics':'session unit elapsed_minutes source_visits reused_sources agents notes'.split()}
def schema():
    for name,h in FIELDS.items():
        with (P/(name+'.csv')).open('x',newline='') as f:csv.writer(f,lineterminator='\n').writerow(h)
    (P/'logic.json').write_text('{}\n')
def rows(name,folder=P,extra=()):
    with (folder/(name+'.csv')).open(encoding='utf-8',newline='') as f:
        d=csv.DictReader(f)
        check(d.fieldnames==FIELDS[name]+list(extra),'wrong header '+name)
        out=list(d)
    check(all(None not in x and None not in x.values() for x in out),'malformed '+name)
    return out
def required(x,fields):
    for k in fields.split():check(x[k].strip() and x[k].strip().lower() not in ('tbd','todo','?','-'),'missing '+k)
def index(a,k):
    b={x[k]:x for x in a}
    check(len(b)==len(a) and all(re.fullmatch(r'[\w.-]+',v) for v in b),'invalid or duplicate '+k)
    return b
def ids(s):
    v=s.split('|') if s else []
    check(len(set(v))==len(v) and all(k and k==k.strip() for k in v),'malformed ID list')
    return set(v)
def plan(base):
    check(sha((P/'plan.csv').read_bytes())==PIN,'pilot population changed')
    d=index(read(P/'plan.csv'),'programme_id')
    for p,r in d.items():
        t=r['target_id']
        check(base.groups[t]=={t} and base.members[t]=={r['row_id']},'target mismatch')
        x=base.cross[r['row_id']]
        check((x['listing_id'],x['rio_code'],x['NAAM_LANG'])==(r['listing_id'],r['rio_code'],r['programme_name']),'identity mismatch')
    return d
def validate_rules(routes,links,rules,logic):
    claims=[];ledger=[]
    for scope,keys in links.items():
        for key in sorted(keys):
            r={k:v or None for k,v in (routes[scope]|rules[key]).items() if k not in ('scope','rule_id','depth','basis','restriction','preparation','planning_role','decision_effect','value_role','original_event','preparation_start','master_entry','duration','timing_rules','qualification','level')}
            if r['value'] is not None:
                v=float(r['value']);check(math.isfinite(v),'invalid threshold')
                r['value']=int(v) if v.is_integer() else v
            r.update(revision=1,row_state='candidate')
            claims.append(r)
            for role,prefix in [('primary',''),('supporting','supporting_')]:
                u=r[prefix+'source_url']
                if not u:continue
                day=r['verified_on']
                ledger.append(dict(record=rid(r),role=role,url=u,locator=r[prefix+'source_section'],
                    source_id='S'+digest(u)[:18],snapshot='V'+digest(u+'|'+day)[:18],checked_on=day,
                    cycle_basis=r['cycle_basis'],publication_date='see evidence',scope=scope,retrieval='pilot',
                    rule_digest=extract(r),retained_file=''))
    if claims:validate(claims,ledger,[],logic)
    else:check(not logic,'unlinked logic')
def evaluate(d,roster,logic,stage,preview=False,topics_required=TOPICS,university='Maastricht University'):
    check(stage in STAGES,'wrong stage')
    work=index(d['work'],'programme_id')
    routes=index(d['routes'],'scope')
    rules=index(d['rules'],'rule_id')
    evidence=index(d['evidence'],'evidence_id')
    reviews=index(d['reviews'],'programme_id')
    issues=index(d['issues'],'issue_id')
    index(d['applications'],'rule_id')
    check(work.keys()<=roster.keys() and reviews.keys()<=work.keys(),'unassigned programme')
    active=stage in ('five_review','five_stop')
    stop=stage=='five_stop'
    if stage=='five_ready':check(not any(d.values()) and not logic,'ready must contain no work')
    check(all(v.get('scope','').split('/')[0] in set(work)|{'*'} for v in logic.values()),'expression outside pilot')
    if active:check(work.keys()==roster.keys(),'whole roster required')
    if stop:check(reviews.keys()==roster.keys(),'missing independent review')
    if stage=='five_review':check(not reviews,'premature review')
    scopes=defaultdict(set); bound=defaultdict(set);used=defaultdict(set);topics=defaultdict(set)
    for k,x in evidence.items():
        required(x,'url locator checked_on cycle fact')
        date.fromisoformat(x['checked_on']);check_url(x['url'],x['locator'])
        check(not re.search(r'(?i)file_id=|token=|<html|data:application|/workspace/',str(x)),'nonpublic capture')
    for s,r in routes.items():
        p=r['programme_id']
        required(r,'intake route_id route_name applicant_scope route_outcome basis')
        check(p in work and r['depth'] in ('full','boundary') and r['basis'] in evidence,'unlinked route')
        check(r['rio_code']==roster[p]['rio_code'] and r['programme_name']==roster[p]['programme_name'] and r['university']==university,'wrong registered identity')
        if r['depth']=='boundary':required(r,'restriction')
        scopes[p].add(s);used[s].add(r['basis'])
    check(len({(v['programme_id'],v['route_id'],v['intake']) for v in routes.values()})==len(routes),'duplicate route')
    check(set(rules)=={r['rule_id'] for r in d['applications']},'orphan rule')
    check(len({encode({k:v for k,v in x.items() if k!='rule_id'}) for x in rules.values()})==len(rules),'duplicate rule')
    for a in d['applications']:
        required(a,'scopes evidence_ids scope_basis')
        k=a['rule_id'];r=rules[k];es=ids(a['evidence_ids'])
        check(es<=evidence.keys() and ids(a['scopes'])<=routes.keys(),'unknown binding')
        for u in [r['source_url'],r['supporting_source_url']]:
            if u:check(any(evidence[i]['url']==u and (u!=r['source_url'] or evidence[i]['checked_on']==r['verified_on']) for i in es),'unverified rule URL/date')
        for s in ids(a['scopes']):
            bound[s].add(k);used[s].update(es)
    validate_rules(routes,bound,rules,logic)
    held=defaultdict(set);cited=defaultdict(set)
    for i,x in issues.items():
        required(x,'scopes rule_ids question consequence trigger owner next_action')
        for s in ids(x['scopes']):
            check(s in routes and ids(x['rule_ids'])<=bound[s],'unlinked issue')
            held[s].update(ids(x['rule_ids']))
    for x in d['coverage']:
        required(x,'scopes topic outcome evidence_ids note')
        check(x['topic'] in topics_required and x['outcome'] in ('captured','silent','explicit absence','not applicable','unresolved'),'topic or disposition')
        es=ids(x['evidence_ids']);ks=ids(x['rule_ids'])
        check(es<=evidence.keys(),'unknown evidence')
        for s in ids(x['scopes']):
            check(s in routes and x['topic'] not in topics[s] and ks<=bound[s],'missing or duplicate scope/topic or wrong rule')
            if x['outcome'] in ('captured','explicit absence','unresolved'):check(ks,'rule required')
            if x['outcome']=='unresolved':check(ks & held[s],'untracked uncertainty')
            if x['outcome']=='explicit absence':check(any(rules[k]['evidence_state']=='explicit absence' for k in ks),'absence without statement')
            topics[s].add(x['topic']);used[s].update(es);cited[s].update(ks)
    sig={};allused=set()
    for p,w in work.items():
        required(w,'collector checked_on status next_action')
        date.fromisoformat(w['checked_on'])
        state=w['status']; ss=scopes[p]
        check(state in ('working','submitted','reviewed','reviewed_open','incomplete','excluded'),'bad status')
        if stage=='five_review':check(state in ('submitted','incomplete','excluded'),'unsubmitted work')
        if stop:check(state in ('reviewed','reviewed_open','excluded','incomplete'),'not terminal')
        if state=='working':continue
        required(w,'inventory_evidence catalogue_result')
        ee=ids(w['inventory_evidence'])
        check(ee<=evidence.keys(),'missing detail check')
        if state!='incomplete':
            if state=='excluded':check(not ss,'exclusion with active scopes')
            else:check(any(routes[s]['depth']=='full' for s in ss),'no UCR scope')
            for s in ss:
                expected=set(topics_required) if routes[s]['depth']=='full' else {'identity','entry'}
                check(expected<=topics[s] and bound[s] and cited[s]==bound[s],'missing scope coverage '+s)
                check(all(k in held[s] for k in bound[s] if rules[k]['evidence_state'] in ('conflict','open','inaccessible')),'unlogged material uncertainty')
        if state in ('reviewed','reviewed_open'):
            check((state=='reviewed_open')==any(held[s] for s in ss),'uncertainty misreported')
        ee.update(i for s in ss for i in used[s]);allused.update(ee)
        kk=set().union(*(bound[s] for s in ss))
        def applies(n):return [r for r in d[n] if ids(r['scopes']) & ss]
        relevant={k:v for k,v in logic.items() if v['scope'].split('/')[0] in (p,'*')}
        sig[p]=sha(encode([w,{s:routes[s] for s in ss},{k:rules[k] for k in kk},applies('applications'),
                          applies('coverage'),applies('issues'),{i:evidence[i] for i in ee},relevant]))
        if p in reviews:
            v=reviews[p]
            required(v,'reviewer checked_on inventory_check offline_pass near_miss uncertainty source_check corrections decision')
            date.fromisoformat(v['checked_on'])
            check(v['reviewer'] not in {item['collector'] for item in work.values()} and v['decision']==state,'self-review or incompatible decision')
            if not preview:check(v['fingerprint']==sig[p],'stale review '+p)
    if active:check(allused==set(evidence),'unused evidence')
    if stop:check(all(r['status']!='incomplete' or r['next_action'].strip() for r in work.values()),'lost incomplete scope')
    metrics={}
    for m in d['metrics']:
        k=(m['session'],m['unit'])
        check(k not in metrics and k[0] in ('collect','review') and k[1] in (set(roster)|{'shared','wall'}),'invalid measurement')
        required(m,'notes')
        for col in ('elapsed_minutes','source_visits','reused_sources','agents'):
            val=float(m[col]);check(math.isfinite(val) and val>=0 and (col=='elapsed_minutes' or val.is_integer()),'metric')
        if k[1]=='wall':check(float(m['elapsed_minutes'])>0,'missing session duration')
        metrics[k]=m
    if active:
        expected={(i,k) for k in set(roster)|{'shared','wall'} for i in (('collect','review') if stop else ('collect',))}
        check(set(metrics)==expected,'missing workload observations')
    return sig
def main(m):
    if not __debug__:raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--seal',choices=STAGES)
    ap.add_argument('--reason',default='')
    args=ap.parse_args()
    if args.test:
        m.run_tests()
        from calibration.excel import check_book
        check_book()
        from calibration.tests import run
        run()
    old=json.loads((HERE/'legacy-handover.json').read_text())
    check(old==m.state('pilot_stop',old['reason']),'prior checkpoint mismatch')
    verify()
    roster=plan(m.cat.Baseline())
    prev=json.loads(m.H.read_text())
    stage=args.seal or prev['stage']
    reason=args.reason if args.seal else prev['reason']
    check(reason.strip(),'missing reason')
    check({f.name for f in P.iterdir()}=={k+'.csv' for k in FIELDS}|{'plan.csv','logic.json'},'unknown or missing pilot files')
    d={k:rows(k) for k in FIELDS}
    logic=json.loads((P/'logic.json').read_text())
    if args.preview:
        print(json.dumps(evaluate(d,roster,logic,'pause',True),indent=2));return
    sig=evaluate(d,roster,logic,stage)
    if args.seal:
        transitions={'pilot_stop':['five_ready'],'five_ready':['five_ready','five_review','pause'],
                     'five_review':['five_stop','pause'],'pause':['pause','five_review','five_stop'],'five_stop':[]}
        check(stage in transitions.get(prev['stage'],[]),'invalid stage transition')
    status=Counter(x['status'] for x in d['work'])
    result=dict(model=m.MODEL,stage=stage,reason=reason,baseline_groups=831,baseline_targets=1549,
                prior_target='MA-46',prior_disposition='reviewed_open',population_complete=False,
                pilot_programmes=list(roster),pilot_status=dict(status),pilot_unassigned=5-len(d['work']),
                pilot_questions=len(d['issues']),next_dispatch={'five_ready':'collect','five_review':'review'}.get(stage),
                data_sha256=sha(encode({p.name:sha(p.read_bytes()) for p in P.iterdir()})))
    if args.seal:
        tmp=m.H.with_suffix('.tmp');tmp.write_text(json.dumps(result,indent=2)+'\n');tmp.replace(m.H)
    else:check(prev==result,'checkpoint mismatch')
    print(json.dumps(result,indent=2))
