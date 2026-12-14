"""Read-only consolidation of reviewed cohorts and one authorised production roster."""
import argparse
import json
from collections import Counter, defaultdict
import planning as p
from calibration import control as c
from calibration.rebuild import DB, HERE, check, sha, read, encode

ROOT = DB/'production'
LIVE = ROOT/'N001'
FOLDERS = {'46':HERE,'47-51':c.P,'52-56':p.old.LIVE,'57-61':p.LIVE,'N001':LIVE}
STAGES = {'production_ready':'five_ready','production_review':'five_review','production_stop':'five_stop','pause':'pause'}
EXTRA = dict(p.EXTRA,rules=p.EXTRA['rules']+['value_role'],issues=['decision_effects','readings'])
EFFECTS = set('curriculum preparation timing grade test selection cycle context proof progression route'.split())
ROLES = set(('indicative best_fit_disputed comparator recommendation grade_minimum exemption progression '
             'degree_size entry_minimum reference deficiency_cap permission programme_load curriculum_constraint '
             'test_score package_bound capacity conversion time_or_attempt evidence_format').split())

def value(r):
    role=r['value_role']
    check(role in ROLES if r['value'] else not role,'missing or unexpected numerical interpretation '+r['rule_id'])
    if role in ('grade_minimum','entry_minimum'):
        check(r['operator'] in ('min','gt'),'minimum requires lower bound')
    if r['operator']=='approx' and r['unit'] in ('EC','ECTS'):
        check(role=='indicative','approximate profile')
    if 'reference ECTS' in r['unit']:
        check(role=='reference','reference credits')

def evaluate(expr,facts):
    """Three-valued evaluation only within one reading of one condition."""
    if isinstance(expr,str):
        check(expr in facts,'unknown predicate')
        return facts[expr]
    check(isinstance(expr,dict) and len(expr)==1,'expression shape')
    op,children=next(iter(expr.items()))
    check(op in ('all','any','one') and isinstance(children,list) and len(children)>1,'operator or operands')
    check(len(set(map(encode,children)))==len(children),'duplicate operand')
    results=[evaluate(item,facts) for item in children]
    if op=='all':
        return False if False in results else None if None in results else True
    if op=='any':
        return True if True in results else None if None in results else False
    return False if results.count(True)>1 else None if None in results else results.count(True)==1

def decision(row,bindings):
    tags=c.ids(row['decision_effects'])
    check(tags and tags<=EFFECTS,'unclassified decision')
    if not row['readings']:
        return
    obj=json.loads(row['readings'])
    check(set(obj)=={'scope','facts','options'},'reading fields')
    scopes=c.ids(row['scopes'])
    if obj['scope']:
        check(obj['scope'] in scopes,'unrelated interpretation')
        scopes={obj['scope']}
    facts=obj['facts']
    options=obj['options']
    check(facts and len(options)>=2 and len(set(map(encode,options.values())))==len(options),'distinct rival readings')
    for s in scopes:
        check(set(facts.values())<=bindings[s] and set(facts.values())&c.ids(row['rule_ids']),'reading outside hold')
    for name,expr in options.items():
        check(name.strip() and evaluate(expr,dict.fromkeys(facts)) is None,'unresolved expression')

def guard(d,logic):
    p.guard(d,logic)
    bound=defaultdict(set)
    for a in d['applications']:
        for s in c.ids(a['scopes']):
            bound[s].add(a['rule_id'])
    held=set()
    for x in d['issues']:
        decision(x,bound)
        held.update((s,k) for s in c.ids(x['scopes']) for k in c.ids(x['rule_ids']))
    rules=c.index(d['rules'],'rule_id')
    for r in rules.values():
        value(r)
    for s,keys in bound.items():
        for k in keys:
            if rules[k]['assessment']=='unverified' or rules[k]['value_role']=='best_fit_disputed':
                check((s,k) in held,'missing decision hold '+s+' '+k)
            if rules[k]['value_role']=='best_fit_disputed':
                check(any(q['readings'] and s in c.ids(q['scopes']) and k in c.ids(q['rule_ids']) and
                          json.loads(q['readings'])['scope'] in ('',s) for q in d['issues']),'missing rival readings')

def roster(base,folder):
    rows=c.index(read(folder/'plan.csv'),'programme_id')
    for pid,row in rows.items():
        group=row['target_id']
        members=base.members[group]
        check(base.groups[group]=={group} and members==c.ids(row['row_ids']),'partial group')
        source=[base.cross[k] for k in members]
        check({x['listing_id'] for x in source}==c.ids(row['listing_ids']),'listing mismatch')
        check(all((x['rio_code'],x['NAAM_LANG'],x['ONDERWIJSAANBIEDER_NAAM'])==
                  (row['rio_code'],row['programme_name'],p.UNI) for x in source),'identity mismatch '+pid)
    return rows

def register(data):
    groups=c.index(read(DB/'operations/review_groups.csv'),'review_group_id')
    out={g:dict(x,batch='',programme_id='',status='unassigned',inventory_evidence='',next_action='')
         for g,x in groups.items()}
    for b,f in FOLDERS.items():
        if b=='46':
            plans=read(DB/'collection/scopes.csv')[:1]
            work={'MA-46':dict(status='reviewed_open',next_action='See scoped questions',inventory_evidence='')}
        else:
            plans=read(f/'plan.csv')
            work=c.index(data['work'] if b=='N001' else read(f/'work.csv'),'programme_id')
        for x in plans:
            pid=x['programme_id']
            row=out[x['target_id']]
            check(not row['batch'],'duplicate group')
            w=work.get(pid,dict(status='reserved',inventory_evidence='',next_action='Collect'))
            row.update(batch=b,programme_id=pid,status=w['status'],next_action=w['next_action'],
                       inventory_evidence='|'.join(b+'.'+k for k in w['inventory_evidence'].split('|') if k))
    check(len(out)==831 and sum(int(x['targets']) for x in out.values())==1549,'population changed')
    check(len({x['programme_id'] for x in out.values() if x['batch']})==26,'identity collision')
    return list(out.values())

def historic(m,test):
    base=m.cat.Baseline()
    plan=p.roster(base)
    rules,questions,paths,trace,logic=p.project(*p.history(m,test),None)
    stop=json.loads((HERE/'tilburg-stop.json').read_text())
    check(p.digest(p.LIVE)==stop['data_sha256']=='e2650aab504e3b035d03cf1b11f708a284ac8dc269c48dd47b44422e2ebca95e','Tilburg changed')
    data={k:c.rows(k,p.LIVE,p.EXTRA.get(k,())) for k in c.FIELDS}
    logic['57-61']=json.loads((p.LIVE/'logic.json').read_text())
    p.guard(data,logic['57-61'])
    c.evaluate(data,plan,logic['57-61'],'five_stop',topics_required=p.TOPICS,university=p.UNI)
    return rules,questions,paths,trace,logic

def build(history,data,live_logic):
    rules,questions,paths,trace,logic=history
    logic['N001']=live_logic
    tables=defaultdict(list)
    tables['register']=register(data)
    tables['trace']=trace
    meanings=c.index(read(ROOT/'values.csv'),'rule_id')
    decisions=c.index(read(ROOT/'decisions.csv'),'issue_id')
    readings=json.loads((ROOT/'readings.json').read_text())
    raw,apps,orig,source,bindings={},{},{},{},defaultdict(set)
    for b,f in FOLDERS.items():
        def rows(k):
            return data[k] if b=='N001' else read(f/(k+'.csv'))
        raw[b]=c.index(rows('rules'),'rule_id')
        apps[b]=c.index(rows('applicability' if b=='46' else 'applications'),'rule_id')
        source[b]=c.index(rows('routes'),'scope')
        if b=='46':
            orig[b]={'Q'+str(j):dict(question=x['question'],consequence=x['treatment'],trigger=x['triggers'],
                  next_action=x['actions'],owner='MA-46',scopes=x['scopes'].replace(' | ','|'),rule_ids=x['condition_ids'].replace(' | ','|'))
                  for j,x in enumerate(rows('questions'),1)}
        else:
            orig[b]=c.index(rows('issues'),'issue_id')
            for e in rows('evidence'):
                tables['evidence'].append(dict(e,evidence_id=b+'.'+e['evidence_id'],batch=b))
        if b in ('57-61','N001'):
            paths.extend(source[b].values())
            for key,x in raw[b].items():
                rules.append(dict(x,batch=b,rule_id=b+'.'+key,source_ids=b+'.'+key,
                                  scopes=apps[b][key]['scopes'],academic_clause=x['source_rule']))
            for x in orig[b].values():
                questions.append(dict(x,batch=b,anchors='|'.join(b+'.'+k for k in x['rule_ids'].split('|'))))
    for b,route_set in source.items():
        for s,x in route_set.items():
            tables['routes'].append(dict(x,batch=b,scope=b+'.'+s,basis=b+'.'+x['basis'] if x.get('basis') else '',
                                         restriction=x.get('restriction',''),preparation=x.get('preparation','legacy')))
    check(len(paths)==len(tables['routes']),'lost scope')
    route_index=c.index(tables['routes'],'scope')
    lookup=defaultdict(set)
    for x in rules:
        b=x['batch']
        key=x['rule_id']
        if key.startswith('summary-'):
            key=b+'.'+key
        first=raw[b][x['source_ids'].split('|')[0].split('.',1)[1]]
        row={k:x[k] for k in rules[0] if k!='scopes'}
        row['rule_id']=key
        for field in ('stage','relation','subject','planning_role','decision_effect'):
            row[field]=first.get(field,'') if 'summary-' not in key else ''
        row['value_role']=x.get('value_role','') if b=='N001' else meanings.pop(key)['value_role'] if x['value'] else ''
        value(row)
        tables['rules'].append(row)
        for s in sorted(c.ids(x['scopes'])):
            scope=b+'.'+s
            check(scope in route_index,'unknown route')
            tables['applications'].append(dict(scope=scope,rule_id=key))
            bindings[scope].add(key)
            for original in x['source_ids'].split('|'):
                local=original.split('.',1)[1]
                a=apps[b][local]
                check(s in c.ids(a['scopes']),'widened claim')
                lookup[scope,raw[b][local]['condition_id'] if b=='46' else local].add(key)
        for original in x['source_ids'].split('|'):
            local=original.split('.',1)[1]
            a=apps[b][local]
            tables['provenance'].append(dict(rule_id=key,original=original,
                evidence_ids='|'.join(b+'.'+i for i in a.get('evidence_ids','').split('|') if i),
                scope_basis=a.get('scope_basis','MA-46 crosswalk'),source_hash=sha(encode(raw[b][local]))))
    for x in questions:
        b=x['batch']
        anchors={k if b=='46' else k.split('.',1)[1] for k in c.ids(x['anchors'])}
        keys=[i for i,v in orig[b].items() if c.ids(v['scopes'])==c.ids(x['scopes']) and
              c.ids(v['rule_ids'])==anchors and (b!='46' or x['question']==v['question'])]
        check(len(keys)==1,'ambiguous original issue '+x['question'])
        ident=b+'.'+keys[0]
        v=orig[b][keys[0]]
        tags=decisions.pop(ident) if b!='N001' else v
        alt=readings.pop(ident,None) if b!='N001' else json.loads(v['readings']) if v['readings'] else None
        if alt:
            alt['facts']={k:b+'.'+z for k,z in alt['facts'].items()}
            if alt['scope']:
                alt['scope']=b+'.'+alt['scope']
        current=dict(issue_id=ident,question=x['question'],primary=tags.get('primary',''),
                     decision_effects=tags['decision_effects'],readings=json.dumps(alt) if alt else '',
                     **{k:v[k] for k in ('consequence','trigger','owner','next_action')})
        tables['issues'].append(current)
        held=set()
        for s in sorted(c.ids(x['scopes'])):
            scope=b+'.'+s
            for k in sorted(anchors):
                check(lookup[scope,k],'lost hold '+ident)
                for key in sorted(lookup[scope,k]):
                    held.add(key)
                    tables['holds'].append(dict(issue_id=ident,scope=scope,rule_id=key,decision_effects=current['decision_effects']))
        decision(dict(current,scopes='|'.join(b+'.'+s for s in x['scopes'].split('|')),rule_ids='|'.join(sorted(held))),bindings)
    check(not (meanings or decisions or readings),'unmapped pilot annotation')
    for name,key in [('rules','rule_id'),('issues','issue_id'),('evidence','evidence_id')]:
        c.index(tables[name],key)
    for name,count in dict(routes=554,rules=1516,applications=14789,issues=187).items():
        check(sum(not x.get('scope',x.get('rule_id',x.get('issue_id'))).startswith('N001.') for x in tables[name])==count,name)
    return tables,logic

def legacy(tables):
    # Reconnect each MA-46 revision to its original dated primary and supporting citations.
    originals={x['original']:x['rule_id'] for x in read(HERE/'crosswalk.csv') if x['rule_id']}
    evidence={}
    refs=defaultdict(set)
    for x in read(DB/'collection/source_links.csv'):
        if x['record'] not in originals:
            continue
        row=dict(url=x['url'],locator=x['locator'],checked_on=x['checked_on'],cycle=x['cycle_basis'],
                 selector=x['role'],fact='',prior_ref=x['snapshot'],batch='46')
        key='46.'+sha(encode(row))[:24]
        evidence[key]=dict(row,evidence_id=key)
        refs['46.'+originals[x['record']]].add(key)
    tables['evidence'].extend(evidence.values())
    catalogue=c.index(tables['evidence'],'evidence_id')
    originals_by_batch={b:c.index(read(folder/'rules.csv'),'rule_id') for b,folder in FOLDERS.items() if b!='N001'}
    for row in tables['provenance']:
        if row['original'].startswith('46.'):
            row['evidence_ids']='|'.join(sorted(refs[row['original']]))
        check(row['evidence_ids'] and c.ids(row['evidence_ids'])<=catalogue.keys(),'missing citation '+row['original'])
        batch,key=row['original'].split('.',1)
        if batch!='N001':
            original=originals_by_batch[batch][key]
            check(sha(encode(original))==row['source_hash'],'source changed')
            urls={catalogue[k]['url'] for k in c.ids(row['evidence_ids'])}
            check({original['source_url'],original['supporting_source_url']}-{''}<=urls,'citation mismatch')
    for row in tables['register']:
        if row['programme_id']=='MA-46':
            row['inventory_evidence']='|'.join(sorted(refs['46.'+read(HERE/'rules.csv')[0]['rule_id']]))
        check(c.ids(row['inventory_evidence'])<=catalogue.keys(),'unknown inventory support')

def summary(tables):
    apps=defaultdict(set)
    holds=defaultdict(set)
    for x in tables['applications']:
        apps[x['scope']].add(x['rule_id'])
    for x in tables['holds']:
        check(x['rule_id'] in apps[x['scope']],'hold outside application')
        holds[x['scope']].add(x['issue_id'])
    for x in tables['register']:
        if not x['batch'] or x['batch']=='N001':
            continue
        pid=x['programme_id']
        scopes={v['scope']:v['depth'] for v in tables['routes'] if v['programme_id']==pid}
        check(bool(scopes)==(pid!='MA-56'),'exclusion status')
        check(all(apps[s] and (depth!='full' or holds[s]) for s,depth in scopes.items()),'unaccounted pilot scope')
        yield dict(programme_id=pid,group=x['review_group_id'],title=x['programme_or_unlinked_variant'],
                   status=x['status'],full=list(scopes.values()).count('full'),boundary=list(scopes.values()).count('boundary'),
                   distinct_rules=len(set().union(*(apps[s] for s in scopes))),applications=sum(len(apps[s]) for s in scopes),
                   distinct_issues=len(set().union(*(holds[s] for s in scopes))))

def tests(tables,history):
    from calibration.tests import run
    def fixture(d,logic):
        for r in d['rules']:
            r.setdefault('value_role','')
        for q in d['issues']:
            q.setdefault('decision_effects','route')
            q.setdefault('readings','')
        guard(d,logic)
    def verify_complete(d):
        from copy import deepcopy
        merged,_=build(deepcopy(history),d,{})
        legacy(merged)
        check(sum(x['status']=='reviewed_open' for x in merged['register'])==25,'batch register')
        check(sum(x['issue_id']=='N001.I' for x in merged['holds'])==10,'ten scoped holds')
        broken=deepcopy(d)
        broken['issues'].clear()
        reject(guard,broken,{})
    def reject(fn,*args):
        try:
            fn(*args)
        except ValueError:
            return
        raise AssertionError('unsafe mutation')
    run(LIVE,p.TOPICS,fixture,p.UNI,verify_complete)
    rules=c.index(tables['rules'],'rule_id')
    for k,role in [('L58.law42','entry_minimum'),('L58.best90','best_fit_disputed'),('F57.math','indicative'),
                   ('B60.LA','reference'),('P61.lasSkills','comparator'),('I59.gpa','grade_minimum')]:
        r=rules['57-61.'+k]
        check(r['value_role']==role,'changed value semantics')
        reject(value,dict(r,value_role=''))
    reject(value,dict(rules['57-61.F57.math'],value_role='entry_minimum'))
    reject(decision,dict(decision_effects='',readings=''),{})
    reject(evaluate,{'any':['a','missing']},{'a':True})
    issue=c.index(tables['issues'],'issue_id')['57-61.I59.q.average']
    options=json.loads(issue['readings'])['options']
    for case,result in [((True,False,True,True),(True,True)),((False,False,True,True),(False,True)),
                        ((False,True,True,True),(True,True)),((False,None,True,True),(None,True)),
                        ((True,False,False,False),(False,True))]:
        facts=dict(zip(['bachelor','exception','standard','equivalent'],case))
        check(tuple(evaluate(expr,facts) for expr in options.values())==result,'IDA rival grade tests')
    check(evaluate({'one':['a','b']},{'a':True,'b':None}) is None,'unknown collapsed')
    reject(transition,{'stage':'production_ready'},'production_stop')
    reject(transition,{'stage':'pause','resume_from':'production_ready'},'production_stop')
    reject(transition,{'stage':'production_stop'},'production_review')

def transition(prev,stage):
    prior=prev['resume_from'] if prev['stage']=='pause' else prev['stage']
    allowed={'tilburg_stop':['production_ready'],'production_ready':['production_review','pause'],
             'production_review':['production_stop','pause']}
    check(stage in allowed.get(prior,[]),'invalid stage transition')
    return prior

def main(m):
    if not __debug__:
        raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--export',type=m.Path)
    action=ap.add_mutually_exclusive_group()
    action.add_argument('--preview',action='store_true')
    action.add_argument('--seal',choices=STAGES)
    ap.add_argument('--reason',default='')
    args=ap.parse_args()
    check({f.name for f in LIVE.iterdir()}=={k+'.csv' for k in c.FIELDS}|{'plan.csv','logic.json'},'unexpected batch file')
    plan=roster(m.cat.Baseline(),LIVE)
    check(len(plan)==10,'ten required')
    d={k:c.rows(k,LIVE,EXTRA.get(k,())) for k in c.FIELDS}
    logic=json.loads((LIVE/'logic.json').read_text())
    guard(d,logic)
    prev=json.loads(m.H.read_text())
    stage=args.seal or prev['stage']
    reason=args.reason if args.seal else prev['reason']
    check(reason.strip(),'missing reason')
    if args.seal:
        prior=transition(prev,stage)
    sig=c.evaluate(d,plan,logic,'pause' if args.preview else STAGES[stage],args.preview,p.TOPICS,p.UNI)
    history=historic(m,args.test)
    if args.test:
        from copy import deepcopy
        frozen=deepcopy(history)
    tables,expressions=build(history,d,logic)
    legacy(tables)
    audit=list(summary(tables))
    check(read(ROOT/'migration.csv')==[{k:str(v) for k,v in x.items()} for x in audit],'migration changed')
    pinned={f:sha((ROOT/f).read_bytes()) for f in ('values.csv','decisions.csv','readings.json','migration.csv','N001/plan.csv')}
    check(sha(encode(pinned))=='83edc9fe964a5b8e091453c1e554967afe310f134f89e8e7edb4ffa1b946ce75','changed migration or roster')
    if args.test:
        tests(tables,frozen)
    if args.preview:
        print(json.dumps(sig,indent=2))
        return
    result=dict(stage=stage,reason=reason,required_models=p.MODELS,baseline_groups=831,baseline_targets=1549,
                population_complete=False,batch='N001',programme_ids=list(plan),
                register_status=dict(Counter(x['status'] for x in tables['register'])),
                batch_status=dict(Counter(x['status'] for x in d['work'])),batch_questions=len(d['issues']),
                next_dispatch={'production_ready':'collect','production_review':'review'}.get(stage),
                data_sha256=sha(encode([pinned,p.digest(LIVE),tables,expressions])))
    if stage=='pause':
        result['resume_from']=prior if args.seal else prev['resume_from']
    if not args.seal:
        check(prev==result,'checkpoint mismatch')
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        for k,rows in tables.items():
            dest=args.export/(k+'.csv')
            p.write(dest,rows)
            check(read(dest)==rows,'round trip '+k)
        (args.export/'logic.json').write_text(json.dumps(expressions,indent=2,ensure_ascii=False)+'\n')
    if args.seal:
        tmp=m.H.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n')
        tmp.replace(m.H)
    print(json.dumps(result,indent=2))
