"""Read-only unless explicitly sealing a validated local handover. Python 3.10+."""
import argparse, csv, io, json, subprocess, sys
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date, datetime
from hashlib import sha256
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'test'))
from common import read_sheet, csvread, sha, extract, rid, live, digest, openpyxl
from validate import need, validate, check_url
from operations import catalogue as cat, batch
C=ROOT/'collection'
O=ROOT/'operations'
H=ROOT/'handover.json'
MODEL='Astra 6.3 Ultra'
PILOT='P-1001O6249-113A920'
def refs(s):return set(s.split('|')) if s else set()
def unique(rows,k):
    d={r[k]:r for r in rows}
    need('' not in d and len(d)==len(rows),'empty or duplicate '+k)
    return d
def table(name):
    fields=json.loads((ROOT/'operations/headers.json').read_text())[name]
    return cat.read(C/(name+'.csv'),fields)
def fingerprint(data):
    return digest(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')))
def condition_book():
    book=C/'requirements.xlsx'
    wb=openpyxl.load_workbook(book,read_only=True)
    need(wb.sheetnames==['admission_requirements'] and all(c.data_type not in ('e','f') for row in wb.active for c in row),'worksheet or formula error')
    wb.close()
    records=read_sheet(book)
    need(records and list(records[0])==list(csvread(ROOT/'test/conditions.csv')[0]),'changed columns')
    links=table('source_links')
    logic=json.loads((C/'logic.json').read_text())
    validate(records,links,table('versions'),logic)
    versions={rid(r):r for r in records}
    for r in read_sheet(ROOT/'Admissions-Test.xlsx'):
        need(rid(r) in versions and dict(versions[rid(r)],row_state=r['row_state'])==r,'lost or edited pilot revision')
    return {rid(r):r for r in live(records)},links,logic,versions
def get_inputs():
    base=cat.Baseline()
    idx=io.StringIO()
    base.index(idx)
    need(idx.getvalue()==(O/'review_groups.csv').read_text(encoding='utf-8-sig'),'different group index')
    data=cat.read(O/'catalogue.csv',cat.FIELDS)
    additions=cat.read(O/'additions.csv',base.add_fields)
    result=cat.audit(base,data,additions)
    groups={t:g for g,ts in base.groups.items() for t in ts}
    parents={x['assigned_target_id']:x['parent_target_id'] for x in additions if x['assigned_target_id'] not in groups}
    for t in parents:
        p=t
        while p in parents and parents[p]:p=parents[p]
        groups[t]=groups.get(p,p)
    return base,data,additions,result,groups
def state(stage,reason,preview=False):
    base,data,adds,report,groups=get_inputs()
    records,links,logic,versions=condition_book()
    work=unique(table('work'),'target_id')
    scopes=unique(table('scopes'),'scope')
    caps=unique(table('captures'),'capture_id')
    facts=table('findings')
    unique(facts,'fact_id')
    checks=table('coverage')
    exceptions=table('exceptions')
    reviews=unique(table('reviews'),'scope')
    unique(list(reviews.values()),'review_ref')
    seeds={rid(r) for r in read_sheet(ROOT/'Admissions-Test.xlsx')}
    assigned={'/'.join(x[k] for k in ('programme_id','route_id','intake')) for x in scopes.values()}
    need(all(k.rsplit('/',1)[0] in assigned for k in records.keys()-seeds),'unassigned new rule')
    for item in data:need(item['evidence_ref'] in caps,'catalogue observation missing')
    for f in facts:
        cat.required(f,'kind detail')
        need(f['capture_id'] in caps and refs(f['condition_refs'])<=versions.keys(),'orphan fact')
    for k,r in caps.items():
        cat.required(r,'source_id snapshot checked_at evaluator webpage_title issuing_unit requested_url final_url section applicant_scope intake source_date authority access')
        check_url(r['final_url'],r['section'])
        datetime.fromisoformat(r['checked_at'])
        need(refs(r['claim_ids'])<=versions.keys() and refs(r['depends_on'])<=caps.keys(),'unknown observation dependency')
        need(not r['supersedes'] or r['supersedes'] in caps,'prior observation missing')
        body=[f for f in facts if f['capture_id']==k]
        need(body,'no structured findings for '+k)
        if preview:print('capture',k,fingerprint(body))
        else:need(r['factual_digest']==fingerprint(body),'changed observation '+k)
    need(scopes.keys()>=reviews.keys(),'orphan receipt')
    need(all(r['scope'] in scopes for r in checks+exceptions),'unknown scope')
    for e in exceptions:
        need(e['condition_key'] in versions and refs(e['source_ids']) and refs(e['source_ids'])<=caps.keys(),'unlinked exception')
        if e['question']:cat.required(e,'owner next_action trigger_for_recheck')
    owned=defaultdict(set)
    byscope=defaultdict(list)
    for k,r in scopes.items():
        cat.required(r,'programme_id target_id route_id intake applicant_scope coverage_basis verified_on owner issuer')
        t=r['target_id']
        need(t in work and r['owner']==work[t]['owner'],'scope ownership')
        need(refs(r['listing_ids'])<={base.cross[i]['listing_id'] for i in base.members[t]},'listing mismatch')
        need(not r['parent_scope'] or r['parent_scope'] in scopes,'parent not found')
        owned[t].add(k)
    for r in checks:
        k=r['scope']
        need(r['evidence_id'] in caps and refs(r['condition_refs'])<=records.keys(),'missing coverage source or condition')
        need(r['topic'] in batch.TOPICS,'invalid topic')
        byscope[k].append(r)
    need(len(checks)==len({(r['scope'],r['topic']) for r in checks}),'duplicate coverage topic')
    signatures={}
    for k,r in scopes.items():
        t=r['target_id']
        rows=byscope[k]
        closed=k in reviews
        if not closed and not (preview and (r['reviewer'] or work[t]['status']=='accepted')):continue
        cat.required(r,'reviewer')
        need(r['reviewer']!=r['owner'],'self review')
        route='/'.join(r[h] for h in ('programme_id','route_id','intake'))+'/'
        keys={v for v in records if v.startswith(route)}
        cited=set().union(*(refs(x['condition_refs']) for x in rows))
        need(keys and keys==cited,'cover exactly the active conditions for '+route)
        need(all(x['collector']==r['owner'] and x['reviewer']==r['reviewer'] for x in rows),'coverage actors')
        outcome=batch.coverage([k],rows,caps)
        applicable=[a for a in data if t in (a['target_id'],a['other_target_id']) or
                    (a['addition_id'] and any(b['addition_id']==a['addition_id'] and b['assigned_target_id']==t for b in adds))]
        extra=[a for a in exceptions if a['scope']==k]
        ids={x['evidence_id'] for x in rows}|{a['evidence_ref'] for a in applicable}
        ids.update(i for x in extra for i in refs(x['source_ids']))
        ids.update(i for i,v in caps.items() if refs(v['claim_ids']) & keys)
        while True:
            expanded=ids.union(*(refs(caps[i]['depends_on']) for i in ids))
            if expanded==ids:break
            ids=expanded
        need(all(any(v in refs(caps[i]['claim_ids']) and records[v]['source_url'] in (caps[i]['requested_url'],caps[i]['final_url']) for i in ids) for v in keys),'capture must match primary source')
        need(keys<=set().union(*(refs(caps[i]['claim_ids']) for i in ids)),'missing first-visit observations')
        rules={i:v for i,v in logic.items() if all(a==b or b=='*' for a,b in zip(route[:-1].split('/'),v['scope'].split('/'),strict=True))}
        payload=[r,rows,extra,applicable,{i:caps[i] for i in ids},[f for f in facts if f['capture_id'] in ids],
                 {i:records[i] for i in keys},[x for x in links if x['record'] in keys],rules]
        signatures[k]=fingerprint(payload)
        if preview:print('scope',k,signatures[k]);continue
        receipt=reviews[k]
        cat.required(receipt,'reviewer checked_on official_comparison positive near_miss exception unresolved corrections')
        date.fromisoformat(receipt['checked_on'])
        need(receipt['reviewer']==r['reviewer'] and all(x['review_ref']==receipt['review_ref'] for x in rows),'wrong receipt')
        need(receipt['digest']==signatures[k],'stale review '+k)
        need(receipt['decision'] in ('accept','block'),'review decision')
        if receipt['decision']=='accept':
            need(outcome=='documented' and not any(x['question'] for x in extra),'open point accepted')
    active={}
    for t,w in work.items():
        cat.required(w,'group_id batch owner status updated_on')
        date.fromisoformat(w['updated_on'])
        g=w['group_id'];status=w['status']
        need(groups.get(t)==g and refs(w['scopes'])==owned[t],'work or scope mismatch')
        need(status in ('working','submitted','blocked','accepted','excluded'),'bad work status')
        if status in ('working','submitted'):
            need(active.setdefault(g,w['owner'])==w['owner'],'competing group owners')
        if status=='blocked':cat.required(w,'blocker next_action recheck_trigger')
        if status not in ('accepted','excluded'):
            cat.required(w,'next_action')
            continue
        need(not w['blocker'] and w['owner']!=w['reviewer'],'approval invalid')
        cat.required(w,'reviewer review_ref')
        local=[x for x in data if t in (x['target_id'],x['other_target_id'])]
        localadds=[x for x in adds if x['assigned_target_id']==t]
        scans=[x for x in data if x['kind']=='scan' and x['scan_id'] in {y['scan_id'] for y in local}]
        main=[x for x in local if x['target_id']==t and x['intake']==cat.PRIMARY and x['applicant_scope']==cat.APPLICANT and x['kind'] in ('link','missing')]
        need(all(x['disposition']!='open' for x in local) and (main or localadds),'missing or open catalogue disposition')
        need(base.members[t]<={x['row_id'] for x in main},'incomplete row review')
        if status=='accepted':
            need(owned[t] and (localadds or any(x['disposition']=='matched' for x in main)),'empty acceptance')
            need({a['listing_id'] for a in main if a['disposition']=='matched'}<=set().union(*(refs(scopes[k]['listing_ids']) for k in owned[t])),'missing listing')
            if not preview:need(all(k in reviews and reviews[k]['decision']=='accept' and reviews[k]['reviewer']==w['reviewer'] for k in owned[t]),'missing independent acceptance')
        else:
            need(main and not localadds and not owned[t] and all(x['disposition'] in ('closed','outside') for x in main),'unsupported exclusion')
        sig=fingerprint([t,w['owner'],w['reviewer'],local,localadds,scans,{k:signatures[k] for k in owned[t]},
                         {x['evidence_ref']:caps[x['evidence_ref']] for x in local+scans}])
        if preview:print('target',t,sig)
        else:need(sig==w['digest'],'target changed '+t)
    if preview:return
    status=Counter(x['status'] for x in work.values())
    waiting=[t for t in groups if t not in work]
    pending=sorted(active)
    next_group=next(iter(pending),None) or next((groups[t] for t in sorted(waiting)),None)
    if not next_group and report['waiting_group_ids']:next_group=report['waiting_group_ids'][0]
    complete=report['complete'] and status['accepted']+status['excluded']==len(groups)
    files=sorted(list(C.glob('*'))+[O/'catalogue.csv',O/'additions.csv'])
    need({f.name for f in C.iterdir()}=={k+'.csv' for k in json.loads((O/'headers.json').read_text())}|{'logic.json','requirements.xlsx'},'unregistered collection file')
    checksum=fingerprint({str(f.relative_to(ROOT)):sha(f) for f in files})
    if stage=='ready':
        need(not work and not data and not adds and not (caps or facts or scopes or checks or reviews or exceptions),'nonempty initial state')
        for f in ['versions.csv','logic.json','source_links.csv','requirements.xlsx']:
            old=ROOT/'Admissions-Test.xlsx' if f.endswith('xlsx') else ROOT/'test'/f
            need(sha(C/f)==sha(old),'initial state differs from rehearsal')
        next_group=PILOT
    if stage in ('pilot_review','pilot_stop'):
        need(all(not x['target_id'] or x['target_id']==PILOT for x in data) and not adds,'pilot catalogue scope exceeded')
        need(set(work)=={PILOT},'pilot limited to first target')
        if stage=='pilot_review':
            need(work[PILOT]['status'] in ('submitted','working','blocked'),'pilot must transfer to reviewer')
            next_group=PILOT
        else:need(work[PILOT]['status'] in ('accepted','excluded','blocked'),'pilot has no disposition')
    if stage=='complete':
        need(complete and not (set(scopes)-reviews.keys()),'premature completion')
        need(set(records)<=set().union(*(refs(x['condition_refs']) for x in checks)),'unreviewed candidate condition')
    if stage=='continue':need(not complete and next_group and (pending or waiting or not report['complete']),'no actionable work')
    if stage in ('pause','pilot_stop'):need(reason.strip(),'missing stop reason')
    if stage=='complete':next_group=None
    return dict(model=MODEL,stage=stage,reason=reason,baseline_targets=len(base.reg),baseline_groups=len(base.groups),
                additional_targets=len(groups)-len(base.reg),unassigned=len(waiting),status=dict(status),
                catalogue_groups_reconciled=report['groups_reconciled'],catalogue_complete=report['complete'],
                next_group=next_group,active_groups=pending,blocked=sorted(t for t,x in work.items() if x['status']=='blocked'),
                data_sha256=checksum)
def run_tests():
    for args in [['../validate_pilot.py'],['population/build.py','--check','population/Admissions-Register.xlsx'],
                 ['test/validate.py'],['test/reconstruct.py'],['verification/verify_independent.py'],
                 ['operations/catalogue.py','--self-test'],['operations/batch.py'],['verification/check_workflow.py']]:
        subprocess.run([sys.executable,'-B',*args],cwd=ROOT,check=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--preview',action='store_true',help='show proposed evidence and review hashes only')
    ap.add_argument('--seal',choices=['ready','pilot_review','pilot_stop','pause','continue','complete'])
    ap.add_argument('--reason',default='')
    args=ap.parse_args()
    if args.test:run_tests()
    if args.preview:state('pause','preview',True)
    else:
        old={} if args.seal else json.loads(H.read_text())
        result=state(args.seal or old['stage'],args.reason if args.seal else old['reason'])
        if args.seal:
            tmp=H.with_suffix('.tmp')
            tmp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
            tmp.replace(H)
        else:need(result==old,'handover differs from verified data')
        print(json.dumps(result,indent=2,ensure_ascii=False))
