"""Reproduce the MA-46 decision view offline. Never edits the source tables."""
import csv, json, hashlib, io, sys, collections
from pathlib import Path
from openpyxl import load_workbook
HERE=Path(__file__).resolve().parent
DB=HERE.parent
OLD=DB/'collection'
ORIGINAL='dcc6c0f4d7287204d09efcfdc0dcb2af2796538b1274f4671098f5e9029c1f7f'
def check(ok,msg):
    if not ok: raise ValueError(msg)
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(row):return json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def contents(rows):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return out.getvalue().encode()
def freeze():
    files=list(OLD.iterdir())+[DB/'operations'/f for f in ('catalogue.csv','additions.csv')]
    check(sha(encode({str(p.relative_to(DB)):sha(p.read_bytes()) for p in files}))==ORIGINAL,'First pilot evidence changed')
    book=load_workbook(OLD/'requirements.xlsx',read_only=True)
    data=book.active.values
    header=next(data)
    rows=[dict(zip(header,row,strict=True)) for row in data if row[0]=='MA-46']
    book.close()
    check(len(rows)==1629 and sum(r['row_state']=='history' for r in rows)==58,'version counts')
    return header,[r for r in rows if r['row_state']=='candidate']
# Narrow, reviewed allowlist for archiving. No stage, source or keyword exclusion.
ARCHIVE={
 'appeals':'appeal-delivery appeal-extension appeal-inaction appeal-interim appeal-late appeal-notice appeal-post appeal-proforma appeal-result appeal-ruling appeal-translation appeal-window code-refusal',
 'price or payment mechanics':'br-fee-bbc br-fee-eu br-fee-other br-payer br-v-cost en-charge en-dual en-guide en-inst en-oldmaster en-resfee en-stat en-transition en-renew tuition-advice',
 'immigration paperwork':'br-v-manual br-v-means br-v-mvv br-v-new br-v-other br-v-signed br-v-transfer en-forms en-fundnew en-fundtransfer en-mvv en-passport permit-annual permit-extension-proof permit-letter permit-tev code-consent code-termination',
 'routine logistics':'br-digid br-enrol-card br-enrol-id br-id br-outside br-photo en-abroad en-address en-check en-digid en-insure en-room id photo studielink-move',
 'other funding':'en-funding en-future'}
OMIT={k:s for s,v in ARCHIVE.items() for k in v.split()}
# Check all entry, selection, academic, workload, proof and progression content even
# on other credentials. Secondary rules stay available, never inferred to apply to UCR.
FULL={'dutch-wo','bridge-wo','um-premaster','listed-premaster'}
BOUNDARY={'listed-nvao','um-bachelor','dutch-hbo','hbo-minor','bridge-hbo','bridge-hbo-review'}
def ref(r):return '/'.join(r[k] for k in ('programme_id','route_id','intake','condition_id'))+'@'+str(r['revision'])
def build():
    h,rows=freeze()
    facts=h[10:28]+h[30:]
    context=h[:10]
    scopes={r['route_id']:r for r in read(OLD/'scopes.csv')}
    check(set(scopes)==FULL|BOUNDARY,'scope drift')
    check(len({encode({k:r[k] for k in facts}) for r in rows})==381,'distinct facts')
    rules={}; applications=collections.defaultdict(list); routes={}; audit=[]; originals={}
    counts=collections.Counter()
    for r in rows:
        k=ref(r);route=r['route_id'];cid=r['condition_id'];s=scopes[route]
        ctx=dict(scope=s['scope'],depth='full' if route in FULL else 'boundary',**{a:r[a] for a in context})
        check(routes.setdefault(route,ctx)==ctx,'inconsistent applicability')
        reason=OMIT.get(cid,'')
        f={a:r[a] for a in facts}
        key='L-'+sha(encode(f))[:20]
        if reason:
            check(not r['choice_group_id'] and not r['credit_pool_id'] and r['stage'] not in ('entry','selection','progression'),'academic exclusion '+cid)
            decision='archive'
        else:
            check(rules.setdefault(key,f)==f,'ID collision')
            applications[key].append(s['scope'])
            decision='retain' if len(applications[key])==1 else 'consolidate'
        counts[decision]+=1
        audit.append(dict(original=k,scope=s['scope'],decision=decision,rule_id=key if not reason else '',reason=reason))
        originals[k]=r
    check(len(originals)==len(rows)==1571,'missing or duplicate original')
    check(set(OMIT)<={r['condition_id'] for r in rows},'unknown archive decision')
    # No unpublished implicit inheritance. Group only on exact evidence and logic.
    rule_rows=[dict(rule_id=k,**v) for k,v in rules.items()]
    links=[dict(rule_id=k,scopes='|'.join(v)) for k,v in applications.items()]
    questions={}
    for e in read(OLD/'exceptions.csv'):
        if not e['question']:continue
        row=originals[e['condition_key']]
        c=row['condition_id']
        state='archive' if c in OMIT else 'cycle recheck' if c=='regs-cycle' else 'boundary' if c in ('proof-scope','br-unlisted','br-review') else 'withhold'
        d=questions.setdefault(e['question'],dict(question=e['question'],treatment=state,condition_ids=set(),scopes=set(),triggers=set(),actions=set()))
        check(d['treatment']==state,'conflicting treatment')
        for label,val in [('condition_ids',c),('scopes',e['scope']),('triggers',e['trigger_for_recheck']),('actions',e['next_action'])]:d[label].add(val)
    qrows=[{k:' | '.join(sorted(v)) if isinstance(v,set) else v for k,v in x.items()} for x in questions.values()]
    check(len(qrows)==17,'unresolved issue loss')
    return {'rules':rule_rows,'applicability':links,'routes':list(routes.values()),'crosswalk':audit,'questions':qrows}
def verify():
    expected=build()
    for name,rows in expected.items():
        check((HERE/(name+'.csv')).read_bytes()==contents(rows),'MA-46 mismatch '+name)
    h,live=freeze()
    original={ref(x):x for x in live}
    active={x['rule_id']:x for x in read(HERE/'rules.csv')}
    ctx={x['scope']:x for x in read(HERE/'routes.csv')}
    app={(x['rule_id'],s) for x in read(HERE/'applicability.csv') for s in x['scopes'].split('|')}
    restored={}
    for x in read(HERE/'crosswalk.csv'):
        src=original[x['original']]
        if x['decision']=='archive':
            check(src['condition_id'] in OMIT,'unsafe removal')
            continue
        app.remove((x['rule_id'],x['scope']))
        f=active[x['rule_id']]
        row={k:ctx[x['scope']][k] for k in h[:10]}
        row.update({k:f[k] for k in h[10:28]+h[30:]})
        row.update(revision=x['original'].split('@')[-1],row_state='candidate')
        check(row=={k:str(v) if v is not None else '' for k,v in src.items()},'failed round trip '+x['original'])
        restored[src['route_id'],src['condition_id']]=row
    check(not app and len(restored)==1149 and len(active)==307,'unaccounted links')
    check(len(OMIT)==63,'archive allowlist changed')
    check(sum(len(x['scopes'].split('|'))>1 for x in expected['applicability'])==216,'shared rule count')
    check(collections.Counter(x['treatment'] for x in expected['questions'])=={'withhold':9,'archive':4,'boundary':3,'cycle recheck':1},'issue count')
    for r in live:
        if r['choice_group_id'] or r['credit_pool_id'] or r['stage'] in ('entry','selection','progression') or r['condition_id'].startswith(('portfolio','lang-','regs-','br-eb','assess-')):
            check((r['route_id'],r['condition_id']) in restored,'lost academic rule')
    def item(k,route='dutch-wo'):return restored[route,k]
    def bridge(k):return item(k,'bridge-wo')
    gre={int(x['position']):x['detail'] for x in read(OLD/'findings.csv') if x['capture_id']=='B001-gregrid'}
    check(all(len(gre[i].split())==41 for i in range(1,42)),'matrix shape')
    check(gre[16].split()[30:32]==['-','+'] and gre[16].split()[-1]=='++','GRE near miss')
    check(float(item('gre-writing')['value'])==3.5 and 'outside' in item('gre-higher')['condition'],'writing or exception')
    check(item('portfolio-course-list')['value']=='10' and item('portfolio-authority')['evidence_state']=='conflict','portfolio uncertainty')
    check(float(bridge('br-gpa')['value'])==7 and 'Below' in bridge('br-proof')['condition'],'bridge threshold')
    check(sum(float(bridge(k)['value']) for k in 'br-ebc2031 br-ebc2032 br-ebc2169 br-ebc2170 br-ebs2068'.split())==30,'bridge workload')
    check('two academic years' in bridge('br-limit')['source_rule'] and '12 months' in bridge('br-v-progress')['source_rule'],'different time limits')
    for k in 'permit-remedy permit-selection permit-tasks permit-file permit-table permit-tuition en-grad en-late en-after las'.split():item(k)
    for k in 'br-v-file br-v-grad br-visa-backstop br-future br-pay br-v-contact code-preparation br-progression'.split():bridge(k)
    print('MA-46 verified. All 35 fields restored for',len(restored),'active links.',len(active),'rule records.',len(live)-len(restored),'archive-only links. Original collection digest intact.')
if __name__=='__main__':
    if sys.argv[1:]==['--build']:
        for name,rows in build().items():(HERE/(name+'.csv')).write_bytes(contents(rows))
    verify()
