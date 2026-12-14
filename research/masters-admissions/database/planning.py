"""Entry and progression pilot, with an offline, reversible planning view."""
import argparse, csv, json, re
from collections import Counter, defaultdict
from pathlib import Path
import academic_control as old
from academic_control import TOPICS, MODELS, digest
from calibration import control as c
from calibration.rebuild import DB, HERE, check, sha, read

LIVE = DB/'tilburg'
STAGES = {'tilburg_ready':'five_ready', 'tilburg_review':'five_review',
          'tilburg_stop':'five_stop','pause':'pause'}
UNI = 'Tilburg University'
EXTRA = {'rules':['planning_role','decision_effect'],'routes':['preparation']}
ROLES = {'identity','entry','selection','evidence','outline','progression'}
INTERNAL = re.compile(r'\b(midterm weighting|exam weighting|resit schedule|tutorial attendance|'
                      r'partial grades?|assessment weights?|thesis defence date|tentamenweging)\b',re.I)

def guard(d,logic):
    old.scope(d,logic)
    for r in d['rules']:
        c.required(r,'planning_role decision_effect')
        role=r['planning_role']
        check(role in ROLES,'unknown planning role')
        check(r['decision_effect'].lower() not in ('academic','applicable','required','none','n/a'),'state the decision')
        if role=='outline':
            check(r['condition_type']=='information' and not any(r[k] for k in
                ('choice_group_id','option_id','credit_pool_id','relation')),'outline cannot impose a gate')
        if role=='progression':
            check(r['stage'] in ('remedy','progression'),'identify the progression decision')
        if role!='progression':
            check(not INTERNAL.search(' '.join(r[k] for k in ('subject','source_rule','condition'))),'internal assessment')
    for item in d['issues']:
        check(not INTERNAL.search(item['question']),'internal issue')
    rules={x['rule_id']:x for x in d['rules']}
    links=defaultdict(set)
    for x in d['applications']:
        for s in c.ids(x['scopes']):
            links[s].add(x['rule_id'])
    complete={x['programme_id'] for x in d['work'] if x['status'] in ('submitted','reviewed','reviewed_open')}
    for r in d['routes']:
        check(r['preparation'] in ('none','local','external'),'unknown preparation')
        check(r['route_outcome']!='bridge' or r['preparation']!='none','bridge type missing')
        if r['programme_id'] not in complete or r['depth']!='full':
            continue
        roles={rules[k]['planning_role'] for k in links[r['scope']]}
        check('entry' in roles,'full route missing entry decision')
        if r['preparation']!='none':
            check(any(rules[k]['planning_role']=='entry' and 'preparation' in rules[k]['decision_effect'].lower()
                      for k in links[r['scope']]),'identify entry to preparation')
            check({'outline','progression'}<=roles,'bridge needs programme outline and onward decision')
    for v in d['coverage']:
        if v['outcome']=='captured' and v['topic']=='progression':
            check(any(rules[k]['planning_role']=='progression' for k in c.ids(v['rule_ids'])),'progression evidence missing')

def history(m,tests):
    plan=old.audit(m,tests)
    d={k:c.rows(k,old.LIVE) for k in c.FIELDS}
    logic=json.loads((old.LIVE/'logic.json').read_text())
    frozen=json.loads((HERE/'academic-stop.json').read_text())
    check(digest(old.LIVE)==frozen['data_sha256']=='0f7e267af53235b1c55f05bce433eb8ad8aa79a6ecc3b890543fc2c46a9d6de0','academic checkpoint changed')
    old.scope(d,logic)
    c.evaluate(d,plan,logic,'five_stop',topics_required=TOPICS)
    check([(x['programme_id'],x['status']) for x in d['work'] if x['status']=='excluded']==[('MA-56','excluded')],'closure')
    if tests:
        from calibration.tests import run
        run(LIVE,TOPICS,guard,UNI)
    return d,logic

def write(path,rows):
    with path.open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def project(d,latest,export):
    items,questions,paths,logic=old.replay()
    apps=c.index(d['applications'],'rule_id')
    for row in d['rules']:
        items.append({k:dict(row,batch='52-56',scopes=apps[row['rule_id']]['scopes'],
                             academic_clause=row['source_rule'])[k] for k in items[0]})
    for x in d['routes']:
        paths.append({k:x[k] for k in paths[0]})
    routes=c.index(paths,'scope')
    check(len(routes)==244 and len({x['programme_id'] for x in paths})==10,'route inventory')
    file=DB/'planning-map.csv'
    check(sha(file.read_bytes())=='31a8153c4f2b98921af9dc32ce77e81fcd91cf664f5ce9a54acd931cb0b614a0','changed decisions')
    changes={(x['cohort'],x['kind'],x['key']):x for x in read(file)}
    def decide(batch,kind,key):
        row=changes.pop(('52-56' if batch=='52-56' else '46-51',kind,key),None)
        return (row['action'],row['planning_text']) if row else ('retain','')
    grouped=defaultdict(list)
    output=[]
    trace=[]
    ids=set()
    # Rule IDs are local to each checkpoint. Keep the cohorts separate.
    for row in items:
        row['rule_id']=row['batch']+'.'+row['rule_id']
    for q in questions:
        if q['batch']!='46':
            q['anchors']='|'.join(q['batch']+'.'+k for k in q['anchors'].split('|'))
    original=c.index(items,'rule_id')
    for row in items:
        key=row['rule_id']
        action,text=decide(row['batch'],'rule',key.split('.',1)[1])
        ids.add(key)
        if action in ('outline','context'):
            check(not row['choice_group_id'] and row['operator']!='lookup','alternative lost')
            for scope in c.ids(row['scopes']):
                grouped[scope,action].append((key,text))
        elif action=='archive':
            check(not row['choice_group_id'] and not row['credit_pool_id'] and row['operator']!='lookup','protected rule')
            ids.remove(key)
        else:
            check(action in ('retain','extract'),'unknown action')
            current=dict(row)
            if action=='extract':
                current.update(academic_clause=text,operator='',value='',unit='',accepted_evidence='')
            output.append(dict(current,source_ids=key))
        trace.append(dict(batch=row['batch'],kind='rule',key=key,action=action,scopes=row['scopes']))
    bundles=defaultdict(list)
    for (scope,role),parts in sorted(grouped.items()):
        bundles[role,tuple(parts)].append(scope)
    for n,((role,parts),scopes) in enumerate(bundles.items(),1):
        keys=[key for key,text in parts]
        labels=list(dict.fromkeys(text for key,text in parts))
        x=dict.fromkeys(items[0],'')
        x.update(batch=original[keys[0]]['batch'],rule_id=f'summary-{n}',scopes='|'.join(scopes),
                 condition_type='information',academic_clause=('Programme subjects, as assigned. ' if role=='outline' else '')+(' · ' if role=='outline' else ' ').join(labels),
                 source_ids='|'.join(keys))
        output.append(x)
    for row in d['issues']:
        action,text=decide('52-56','issue',row['issue_id'])
        if action!='archive':
            anchors='|'.join('52-56.'+k for k in row['rule_ids'].split('|'))
            check(c.ids(anchors)<=ids,'lost academic issue anchor '+row['issue_id'])
            questions.append(dict(batch='52-56',scopes=row['scopes'],question=text or row['question'],anchors=anchors))
        trace.append(dict(batch='52-56',kind='issue',key=row['issue_id'],action=action,scopes=row['scopes']))
    check(not changes,'unknown decision key')
    for q in questions:
        if q['batch']=='46':
            check(c.ids(q['anchors'])<={original[k]['condition_id'] for k in ids if original[k]['batch']=='46'},'MA-46 issue')
        else:
            check(c.ids(q['anchors'])<=ids,'lost hold')
    bound={(k,s) for r in output for k in c.ids(r['source_ids']) for s in c.ids(r['scopes'])}
    check(bound=={(k,s) for k in ids for s in c.ids(original[k]['scopes'])},'lost or widened route')
    check({s for k,s in bound}==routes.keys(),'missing route')
    for k in ['S.gre-hds','P48.nl-pairs','P49.r.followup','P53.dd.period','P53.dd.depart','P54.partial',
              'P55.load','R55.shortfall','R.listdiff','R54.quant','R52.RU.thesis','P52X.EUR.ucr']:
        check(any(x['rule_id'].split('.',1)[-1]==k for x in output),'lost exception '+k)
    for batch in ['46','47-51','52-56']:
        def totals(rows):
            l=[x for x in rows if x['batch']==batch]
            return len(l),sum(len(c.ids(x['scopes'])) for x in l)
        print(batch,totals(items),'to',totals(output),'questions',sum(x['batch']==batch for x in questions))
    print('Disposition',Counter(x['action'] for x in trace if x['kind']=='rule'),'summaries',len(bundles))
    check(len(output)==1036 and len(questions)==122 and len(bundles)==27,'replay changed')
    check(sum(len(c.ids(x['scopes'])) for x in output)==7846,'application total')
    check(all(x['academic_clause'] and all(i in original and original[i]['source_url'] and
              original[i]['source_section'] for i in c.ids(x['source_ids'])) for x in output),'missing provenance')
    check(all(c.ids(q['scopes'])<=routes.keys() for q in questions),'lost issue scope')
    if export:
        export.mkdir(parents=True,exist_ok=False)
        for name,rows in [('rules',output),('questions',questions),('routes',paths),('trace',trace)]:
            write(export/(name+'.csv'),rows)
        with (export/'logic.json').open('x') as out:
            json.dump({'47-51':logic,'52-56':latest},out,indent=2,ensure_ascii=False)

    return output,questions,paths,trace,{"47-51":logic,"52-56":latest}

def roster(base):
    path=LIVE/'plan.csv'
    check(sha(path.read_bytes())=='ba49314a5cce2156d405f8fc6f2ab287bc2a0f674228f437a61d6121387bc802','changed roster')
    plan=c.index(read(path),'programme_id')
    for p,r in plan.items():
        t=r['target_id']
        keys=c.ids(r['row_ids'])
        check(base.groups[t]=={t} and base.members[t]==keys,'incomplete group '+p)
        source=[base.cross[i] for i in keys]
        check({x['listing_id'] for x in source}==c.ids(r['listing_ids']),'listing mismatch')
        check(all((x['rio_code'],x['NAAM_LANG'],x['ONDERWIJSAANBIEDER_NAAM'])==
                  (r['rio_code'],r['programme_name'],UNI) for x in source),'wrong identity')
    return plan
def main(m):
    if not __debug__: raise SystemExit('Run without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('--test',action='store_true')
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--export',type=m.Path)
    ap.add_argument('--seal',choices=STAGES)
    ap.add_argument('--reason',default='')
    args=ap.parse_args()
    plan=roster(m.cat.Baseline())
    project(*history(m,args.test),args.export)
    check({f.name for f in LIVE.iterdir()}=={k+'.csv' for k in c.FIELDS}|{'plan.csv','logic.json'},'unexpected trial files')
    prev=json.loads(m.H.read_text())
    stage=args.seal or prev['stage']
    reason=args.reason if args.seal else prev['reason']
    check(reason.strip(),'missing reason')
    d={k:c.rows(k,LIVE,EXTRA.get(k,())) for k in c.FIELDS}
    logic=json.loads((LIVE/'logic.json').read_text())
    guard(d,logic)
    if args.preview:
        print(json.dumps(c.evaluate(d,plan,logic,'pause',True,TOPICS,UNI),indent=2))
        return
    c.evaluate(d,plan,logic,STAGES[stage],topics_required=TOPICS,university=UNI)
    if args.seal:
        allowed={'academic_stop':['tilburg_ready'],'tilburg_ready':['tilburg_review','pause'],
                 'tilburg_review':['tilburg_stop','pause'],'pause':['pause','tilburg_review','tilburg_stop']}
        check(stage in allowed.get(prev['stage'],[]),'invalid stage transition')
    result=dict(stage=stage,reason=reason,required_models=MODELS,baseline_groups=831,baseline_targets=1549,
                population_complete=False,pilot_programmes=list(plan),pilot_status=dict(Counter(x['status'] for x in d['work'])),
                pilot_unassigned=5-len(d['work']),pilot_questions=len(d['issues']),
                next_dispatch={'tilburg_ready':'collect','tilburg_review':'review'}.get(stage),data_sha256=digest(LIVE))
    if args.seal:
        tmp=m.H.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n')
        tmp.replace(m.H)
    else:
        check(prev==result,'checkpoint mismatch')
    print(json.dumps(result,indent=2))
