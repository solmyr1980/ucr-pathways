"""Academic-only trial. Frozen cohorts are validated separately from live tables."""
import argparse, csv, json, re
from collections import Counter
from calibration import control as c
from calibration.rebuild import DB, HERE, check, sha, read, encode

LIVE = DB / 'academic'
MAP = DB / 'academic-map.csv'
TOPICS = [t for t in c.TOPICS if t != 'timing']
STAGES = {'academic_ready':'five_ready', 'academic_review':'five_review',
          'academic_stop':'five_stop', 'pause':'pause'}
MODELS = {'collect':'Astra 6.3 High', 'review':'Astra 6.3 Ultra'}
BLOCK = re.compile(r'\b(visa[s]?|residence permits?|immigration|fees?|tuition|payments?|scholarships?|'
                   r'studielink|myapplication|passport[s]?|housing|insurance|application deadlines?|'
                   r'enrol[l]?ment deadlines?|bank transfers?|processing times?|leges|collegegeld|'
                   r'visum|verblijfsvergunning|aanmelddeadline)\b|€', re.I)

def digest(folder):
    return sha(encode({p.name:sha(p.read_bytes()) for p in folder.iterdir()}))

def roster(base):
    path = LIVE/'plan.csv'
    check(sha(path.read_bytes()) == 'dbc279bc7f418ab0f61ef97d634d3afc3a45109e7c613464d7da84b7ed3927c8','changed roster')
    plan = c.index(read(path),'programme_id')
    for p,r in plan.items():
        t = r['target_id']
        keys = c.ids(r['row_ids'])
        check(base.groups[t] == {t} and base.members[t] == keys,'incomplete register group '+p)
        source = [base.cross[i] for i in keys]
        check({x['listing_id'] for x in source} == c.ids(r['listing_ids']),'listing mismatch')
        check(all((x['rio_code'],x['NAAM_LANG']) == (r['rio_code'],r['programme_name']) for x in source),'identity mismatch')
    return plan

def scope(d,logic):
    for table,rows in d.items():
        if table == 'metrics':
            continue
        for row in rows:
            for field,value in row.items():
                if field in ('url','source_url','supporting_source_url','locator','source_section','supporting_source_section'):
                    continue
                check(not BLOCK.search(value),f'outside academic scope in {table}.{field}')
    check(not BLOCK.search(str(logic)),'nonacademic expression')
    check(all(x['topic'] in TOPICS for x in d['coverage']),'unknown academic topic')
    for r in d['rules']:
        check(r['stage'] != 'enrolment','record the academic stage instead')
    for v in d['reviews']:
        for tag in ('academic','evidence','scope'):
            check(re.search(r'\b'+tag+r'=\d+\b',v['corrections']),'missing correction count '+tag)

def replay(export=None):
    check(sha(MAP.read_bytes()) == '8a78669c3ea8c6dec7f95defe5d9c13a09343361144590a54f95d04ffaf496b4','changed academic decisions')
    decisions = read(MAP)
    remaining = {(x['batch'],x['kind'],x['id']):x for x in decisions}
    check(len(remaining)==len(decisions),'duplicate decision')
    output,questions,paths = [],[],[]
    for batch,folder,table,qt in [('46',HERE,'applicability','questions'),('47-51',c.P,'applications','issues')]:
        routes = c.index(read(folder/'routes.csv'),'scope')
        for route in routes.values():
            paths.append({k:v for k,v in route.items() if k not in ('basis','restriction')})
        apps = c.index(read(folder/(table+'.csv')),'rule_id')
        active,covered,options,all_options = set(),set(),set(),set()
        counts = Counter()
        for r in read(folder/'rules.csv'):
            key = r['rule_id']
            a = remaining.pop((batch,'rule',key))
            links = c.ids(apps[key]['scopes'])
            check(links and links<=routes.keys(),'unknown historical scope')
            def choices():
                return {(s,r['choice_group_id'],r['option_id']) for s in links if r['choice_group_id']}
            all_options.update(choices())
            if a['action']=='archive':
                check(not r['credit_pool_id'] and not (r['operator']=='lookup'),'lost pool or lookup')
                continue
            active.add(key)
            options.update(choices())
            covered.update(links)
            counts['rules']+=1
            counts['applications']+=len(links)
            clause = a['academic_clause'] or r['source_rule']
            row = {k:r[k] for k in ('rule_id','condition_id','condition_type','operator','value','unit',
                'applies_if','cycle_basis','choice_group_id','option_id','credit_pool_id','assessment','evidence_state','verified_on',
                'source_url','source_section','supporting_source_url','supporting_source_section')}
            if r['condition_id'] in ('br-decision-min','referral195','completion195') or key in ('B.referral195','B.completion195'):
                row.update(operator='',value='',unit='')
            if key=='P47.pending-certificate':
                row['applies_if']='MSc assessment while pre-master completion is pending'
            proof=r['accepted_evidence']
            if 'exclusively English instruction' in proof:
                proof='Institutional statement of exclusively English instruction.'
            elif 'MyApplication delivery' in proof:
                proof='Proof of the qualification underlying the offer.'
            elif 'applicable portal tasks' in proof:
                proof='Named UM pre-master certificate.'
            elif 'Add translation' in proof:
                proof='Official transcript with overall GPA.'
            elif 'B002-ngrad' in proof:
                proof='Institutional statement confirming actual graduation.'
            row['accepted_evidence']=proof
            check(not BLOCK.search(proof),'nonacademic proof '+key)
            check(not BLOCK.search(clause), "out-of-scope clause "+key)
            output.append(dict(batch=batch,scopes=apps[key]['scopes'],academic_clause=clause,**row))
        check(options==all_options and covered==routes.keys(),'lost option or route')
        for q in read(folder/(qt+'.csv')):
            key = q.get('issue_id',q['question'])
            a = remaining.pop((batch,'question',key))
            if a['action']=='archive':
                continue
            check(c.ids(q.get('rule_ids',''))<=active,'open question lost a rule')
            counts['questions']+=1
            questions.append(dict(batch=batch,scopes=q['scopes'].replace(' | ','|'),question=a['academic_clause'] or q['question'],
                                  anchors=q.get('rule_ids',q.get('condition_ids'))))
        print(batch,dict(counts))
        check(tuple(counts.values())==((216,715,12) if batch=='46' else (372,2192,30)),'replay mismatch')
    check(not remaining,'orphan disposition')
    by_id={x['rule_id']:x for x in output}
    for key,fragment in [('S.gre-hds','does not bypass'),('P48.nl-pairs','Hogeschool Utrecht'),
                         ('P49.r.followup','EBC2170'),('S.faq-english','IELTS')]:
        check(fragment.lower() in by_id[key]['academic_clause'].lower(),'lost exception '+key)
    # Project the four MSc and preparation tests onto academic predicates.
    # Remove only the official delivery step, retaining all score conditions.
    logic=json.loads((c.P/'logic.json').read_text())
    def academic(node):
        if isinstance(node,str):
            return node
        op,items=next(iter(node.items()))
        if op=='not':
            return {'not':academic(items)}
        check(op in ('all','any','one') and ('sent' not in items or op=='all'),'unexpected logic')
        children=[academic(i) for i in items if i!='sent']
        check(children,'empty academic expression')
        return {op:children}
    def truth(node,values):
        if isinstance(node,str):
            return values[node]
        op,items=next(iter(node.items()))
        if op=='not':
            return not truth(items,values)
        xs=[truth(i,values) for i in items]
        return {'all':all(xs),'any':any(xs),'one':sum(xs)==1}[op]
    from itertools import product
    for entry in logic.values():
        original=entry['expression']
        entry['facts'].pop('sent')
        entry['expression']=academic(entry['expression'])
        for bits in product([True,False],repeat=len(entry['facts'])):
            values=dict(zip(entry['facts'],bits))
            check(truth(original,dict(values,sent=True))==truth(entry['expression'],values),'academic alternative changed')
        entry['purpose']='Academic proof only. Keep unresolved inputs unknown. Never infer admission.'

    if export:
        export.mkdir(exist_ok=True,parents=True)
        with (export/'logic.json').open('x') as out:
            json.dump(logic,out,indent=2,ensure_ascii=False)
        for name,data in [('rules',output),('questions',questions),('routes',paths)]:
            with (export/(name+'.csv')).open('x',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
                w.writeheader()
                w.writerows(data)

def audit(m,tests):
    if tests:
        m.run_tests()
        from calibration.excel import check_book
        from calibration.tests import run
        check_book()
        run()
        run(LIVE,TOPICS,scope)
        for text in ['visa','tuition fees','application deadline','payment','residence permit','scholarship','Studielink']:
            try:
                scope({'evidence':[{'fact':text}],'rules':[],'reviews':[],'coverage':[]},{})
            except ValueError:
                continue
            raise AssertionError(text)
        scope({'evidence':[{'fact':'English waiver for an English-taught degree'}],'rules':[],'reviews':[],'coverage':[]},{})
    old=json.loads((HERE/'legacy-handover.json').read_text())
    check(old==m.state('pilot_stop',old['reason']),'MA-46 changed')
    c.verify()
    base=m.cat.Baseline()
    frozen=json.loads((HERE/'five-stop.json').read_text())
    check(digest(c.P)==frozen['data_sha256']=='ad8c283dba7aec8d8e916908de91e79c1d726c111fb8d507a0fdf5bce5a51b8c','historical pilot changed')
    c.evaluate({k:c.rows(k) for k in c.FIELDS},c.plan(base),json.loads((c.P/'logic.json').read_text()),'five_stop')
    return roster(base)

def main(m):
    if not __debug__: raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--export',type=m.Path)
    ap.add_argument('--seal',choices=STAGES)
    ap.add_argument('--reason',default='')
    args=ap.parse_args()
    plan=audit(m,args.test)
    replay(args.export)
    check({f.name for f in LIVE.iterdir()}=={k+'.csv' for k in c.FIELDS}|{'plan.csv','logic.json'},'unexpected trial files')
    prev=json.loads(m.H.read_text())
    stage=args.seal or prev['stage']
    reason=args.reason if args.seal else prev['reason']
    check(reason.strip(),'missing reason')
    d={k:c.rows(k,LIVE) for k in c.FIELDS}
    logic=json.loads((LIVE/'logic.json').read_text())
    scope(d,logic)
    if args.preview:
        print(json.dumps(c.evaluate(d,plan,logic,'pause',True,TOPICS),indent=2))
        return
    c.evaluate(d,plan,logic,STAGES[stage],topics_required=TOPICS)
    if args.seal:
        allowed={'five_stop':['academic_ready'],'academic_ready':['academic_review','pause'],
                 'academic_review':['academic_stop','pause'],'pause':['pause','academic_review','academic_stop']}
        check(stage in allowed.get(prev['stage'],[]),'invalid stage transition')
    result=dict(stage=stage,reason=reason,required_models=MODELS,baseline_groups=831,baseline_targets=1549,
                population_complete=False,pilot_programmes=list(plan),pilot_status=dict(Counter(x['status'] for x in d['work'])),
                pilot_unassigned=5-len(d['work']),pilot_questions=len(d['issues']),
                next_dispatch={'academic_ready':'collect','academic_review':'review'}.get(stage),data_sha256=digest(LIVE))
    if args.seal:
        tmp=m.H.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n')
        tmp.replace(m.H)
    else:
        check(prev==result,'checkpoint mismatch')
    print(json.dumps(result,indent=2))
