"""Reusable structural gates plus a locked reference check and deliberate corruptions."""
from common import *
from collections import Counter,defaultdict
from datetime import date
from urllib.parse import urlparse
import copy,re,itertools
def need(test,msg):
    if not test:raise ValueError(msg)
def tree(e,allowed):
    if isinstance(e,str):need(e in allowed,'unknown logic input '+e);return [e]
    need(type(e)==dict and len(e)==1,'one operator per node')
    op,arg=next(iter(e.items()))
    if op=='not':return tree(arg,allowed)
    if op=='at_least':
        need(isinstance(arg,list) and type(arg[0])==int and 0<arg[0]<len(arg),'invalid count')
        arg=arg[1:]
    need(op in ['all','any','one','at_least'] and isinstance(arg,list) and len(arg)>1,'operator or branch count')
    need(len(set(json.dumps(a,sort_keys=True) for a in arg))==len(arg),'repeated logic child')
    return sum((tree(a,allowed) for a in arg),[])
def evaluate(e,values):
    # F = false, T = true, ? = insufficient evidence. No IP or curricular interpretation.
    if isinstance(e,str):return values.get(e,'?')
    op,a=next(iter(e.items()))
    if op=='not':return {'T':'F','F':'T','?':'?'}[evaluate(a,values)]
    args=a[1:] if op=='at_least' else a
    v=Counter(evaluate(x,values) for x in args)
    if op=='one':
        if v['T']>1:return 'F'
        return '?' if v['?'] else ('T' if v['T']==1 else 'F')
    k=a[0] if op=='at_least' else len(args) if op=='all' else 1
    return 'T' if v['T']>=k else 'F' if v['T']+v['?']<k else '?'
def check_url(u,loc):
    a=urlparse(u or '')
    need(a.scheme=='https' and '.' in (a.hostname or '') and not a.username and a.path.strip('/'),'missing source or unspecific URL')
    need(loc and len(loc.strip())>=2 and loc.strip().lower() not in ['tbd','unknown','page','n/a'],'missing source section')
def validate(rows,ledger,edges,logic,*,frozen=False):
    need(rows,'empty input')
    active=live(rows)
    versions={rid(r):r for r in rows}
    need(len(versions)==len(rows),'duplicate revision')
    need(len({key(r) for r in active})==len(active),'duplicate active key')
    history={rid(r) for r in rows if r['row_state']=='history'}
    need({x['previous'] for x in edges}==history,'missing or false retirement')
    need(len(set((x['previous'],x['successor']) for x in edges))==len(edges),'duplicate supersession edge')
    for k,r in versions.items():
        if r['revision']>1:need(any(t['successor']==k and t['previous'].split('@')[0]==key(r) for t in edges),'missing revision predecessor')
    for x in edges:
        a,b=x['previous'],x['successor']
        need(b in versions and b!=a and x['reason'] and a.split('/')[0]==b.split('/')[0],'invalid successor')
        if a.split('@')[0]==b.split('@')[0]:need(versions[b]['revision']>versions[a]['revision'],'backwards revision')
    def closure(k,seen):
        need(k not in seen,'revision cycle')
        if k in history:
            for t in (x['successor'] for x in edges if x['previous']==k):closure(t,seen|{k})
    for k in history:closure(k,set())
    pg={};route={};choices=defaultdict(lambda:defaultdict(set));pools=defaultdict(list)
    for r in rows:
        need(all(str(r.get(k) or '').strip() for k in 'programme_id university programme_name intake route_id route_name applicant_scope route_outcome condition_id condition_type subject condition source_rule assessment verified_on cycle_basis stage evidence_state'.split()),'missing identity or operative rule')
        need('/' not in r['condition_id']+r['programme_id']+r['route_id'] and '@' not in key(r),'unsafe key delimiter')
        need(r['row_state'] in ['candidate','history'] and type(r['revision'])==int and r['revision']>=1,'version fields')
        need(r['intake']=='unstated' or re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',r['intake']),'intake syntax')
        need(date.fromisoformat(r['verified_on'])<=date.fromisoformat(DATE) if frozen else bool(date.fromisoformat(r['verified_on'])),'verification date')
        need(isinstance(r['rio_code'],str) and re.fullmatch('[0-9]{5}',r['rio_code']) or r['rio_code'] is None and not frozen,'code must be text')
        check_url(r['source_url'],r['source_section'])
        if r['supporting_source_url'] or r['supporting_source_section']:check_url(r['supporting_source_url'],r['supporting_source_section'])
        op,v,u=r['operator'],r['value'],r['unit']
        need((op in [None,'lookup'] and v is None and u is None) or (op in ['min','max','equal','approx','stated','gt','lt'] and type(v) in (float,int) and u),'numeric rule inconsistent')
        need(r['assessment'] in ['unverified','individual_review','not_published','explicit'],'assessment')
        need(r['evidence_state'] in ['stated','explicit absence','silent','open','conflict','inaccessible'],'evidence state')
        need((r['assessment']=='not_published')==(r['evidence_state']=='silent'),'silence misclassified')
        if r['evidence_state'] in ['conflict','inaccessible']:need(r['assessment']=='unverified','uncertainty lost')
        if r['evidence_state']=='explicit absence':need(r['assessment']=='explicit' and r['condition_type']=='information','explicit absence is not a requirement')
        need(r['stage'] in ['entry','application','selection','remedy','progression','enrolment'],'stage')
        need(r['route_outcome'] in ['individual_assessment','bridge','direct_eligibility'],'route outcome')
        need(r['condition_type'] in ['required','information','selection','recommended','conditional_outcome'],'condition type')
        need(bool(r['choice_group_id'])==bool(r['option_id']),'choice-option mismatch')
        if r['row_state']=='history':continue
        pid=r['programme_id'];k=(pid,r['intake'],r['route_id'])
        identity=tuple(r[t] for t in ['university','programme_name','specialisation','rio_code'])
        s=tuple(r[t] for t in ['route_name','applicant_scope','route_outcome'])
        need(pg.setdefault((pid,r['intake']),identity)==identity,'inconsistent programme')
        need(route.setdefault(k,s)==s,'inconsistent route scope')
        if r['choice_group_id']:choices[k,r['choice_group_id']][r['option_id']].add(r['condition_type'])
        if r['credit_pool_id']:pools[k,r['credit_pool_id']].append(r)
    for g,d in choices.items():
        need(len(d)>1 and all('required' in types for types in d.values()),'incomplete choice')
    for (k,name),d in pools.items():
        for r in d:
            rel=r['relation'] or ''
            if rel.startswith(('cap within ','subset of ')):
                other=rel.split()[-1]
                need(any(x['condition_id']==other and x['unit']==r['unit'] and x['operator']=='min' for x in d),'pool link broken')
                need(r['operator']==('max' if rel.startswith('cap') else 'min'),'bound direction')
    for ident,rule in logic.items():
        scope=rule['scope'].split('/')
        scopes=defaultdict(set)
        for x in active:
            pr,ro,it,ci=key(x).split('/')
            if all(a==b or b=='*' for a,b in zip([pr,ro,it],scope,strict=True)):scopes[ro].add(ci)
        need(scopes,'logic scope absent')
        for allowed in scopes.values():
            if 'facts' in rule:need(rule['anchor'] in allowed,'missing source for predicates')
            tree(rule['expression'],rule.get('facts',allowed))
    for r in active:
        if (r['relation'] or '').startswith('logic.json#'):need(r['relation'].split('#')[1] in logic,'missing logic')
    seen=set()
    for x in ledger:
        vk=x['record'];role=x['role'];need(vk in versions,'orphan citation')
        need((vk,role) not in seen,'duplicate citation');seen.add((vk,role))
        r=versions[vk];p='' if role=='primary' else 'supporting_'
        if role in ['primary','supporting']:need((x['url'],x['locator'])==(r[p+'source_url'],r[p+'source_section']),'row citation differs from ledger')
        check_url(x['url'],x['locator'])
        need(x['source_id']=='S'+digest(x['url'])[:18] and x['snapshot']=='V'+digest(x['url']+'|'+x['checked_on'])[:18],'wrong source version')
        need(x['cycle_basis'] and x['publication_date'] and x['scope'] and x['checked_on'] and x['retrieval'],'missing evidence context')
        need(x['rule_digest']==extract(r),'unreviewed rule edit')
        if x['retained_file']:
            f=(P/x['retained_file']).resolve()
            need(f.is_relative_to(P.resolve()) and f.is_file() and sha(f)==x['retained_sha256'],'missing or changed retained evidence')
    need(all((k,'primary') in seen and (not r['supporting_source_url'] or (k,'supporting') in seen) for k,r in versions.items()),'claim without evidence')
    if frozen:
        orig=read_sheet(XLS);headers=list(orig[0])
        need([{h:r[h] for h in headers} for r in rows[:len(orig)]]==orig,'originals altered')
        need(len({x['programme_id'] for x in active})==11 and len(route)==50,'pilot coverage or intake loss')
        csvrows=csvread(HERE/'conditions.csv')
        need(len(rows)==len(csvrows) and all({k:str(v) if v is not None else '' for k,v in x.items()}==y for x,y in zip(rows,csvrows)),'CSV and Excel disagree')
    return True
def mutations(data,ledger,links,logic):
    results=[]
    def reject(title,f):
        r,d,v,l=copy.deepcopy((data,ledger,links,logic))
        f(r,d,v,l)
        try:validate(r,d,v,l)
        except ValueError as err:results.append(dict(defect=title,result='rejected',diagnostic=str(err)))
        else:raise AssertionError(title)
    def change(n,route,c,field,value):
        def fn(r,*_):fresh('MA-%02d'%n,route,c,r)[field]=value
        return fn
    reject('duplicate claim',lambda r,*_:r.append(r[0]))
    reject('remove source URL',lambda r,*_:r[0].update(source_url=None))
    reject('remove section',lambda r,*_:r[0].update(source_section=''))
    reject('date after permitted month',lambda r,*_:r[0].update(intake='2027-13'))
    reject('silence treated as denial',change(32,'general-dutch-wo','statistics-minimum','evidence_state','explicit absence'))
    reject('individual review treated as confirmed',change(8,'other-dutch-wo','checklist-topics','assessment','explicit'))
    reject('numeric RIO code',lambda r,*_:r[0].update(rio_code=66601))
    reject('conflicting route identity',lambda r,*_:r[0].update(applicant_scope='different'))
    reject('lost units',change(4,'related-wo','methods','unit',None))
    reject('split media pool',change(22,'subject-credit','introductory-cap','credit_pool_id','extra'))
    reject('reversed proof bound',change(43,'related-mathematics','rigorous-analysis','operator','max'))
    reject('orphan alternative',change(7,'dutch-wo-track','biophysics','option_id',None))
    reject('broken nested option',lambda r,d,v,l:l['IB-test']['expression']['any'].append('missing-test'))
    reject('duplicated count option',lambda r,d,v,l:l['CNS'].update(expression={'at_least':[2,'neuroscience','neuroscience']}))
    reject('missing retirement',lambda r,d,v,l:v.pop(0))
    reject('missing citation',lambda r,d,v,l:d.pop(0))
    reject('lookup without retained data',lambda r,d,v,l:next(x for x in d if 'ma-32' in x['retained_file']).update(retained_file='evidence/missing'))
    reject('unsupported number change',change(8,'other-dutch-wo','writing','value',5))
    return results
if __name__=='__main__':
    rows=read_sheet(TEST)
    ledger=csvread(HERE/'source_links.csv')
    edges=csvread(HERE/'versions.csv')
    logic=json.loads((HERE/'logic.json').read_text())
    w=openpyxl.load_workbook(TEST,read_only=True)
    need(w.sheetnames==['admission_requirements'] and all(c.data_type not in ['f','e'] for row in w.active for c in row),'workbook structure')
    validate(rows,ledger,edges,logic,frozen=True)
    tests=mutations(rows,ledger,edges,logic)

    print(f'PASS. {len(rows)} rows, {len(live(rows))} candidates, {len(edges)} version links, {len(ledger)} source pointers, {len(tests)} rejected defects.')
