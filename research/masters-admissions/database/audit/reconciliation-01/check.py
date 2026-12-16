"""Rebuild targeted paired decisions against the pinned national view. No dispatch."""
import csv
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
DB=HERE.parents[1]
sys.path.insert(0,str(DB))
import reconciliation as rr
from coverage_gate import KEY, HOST, TESTS
from inventory import build as inventory
from repair import require, fingerprint, digest

# Only tests with a substantive, evidenced determination may be bound.
# A partial observation is retained in the national view without closing a broad test.
LOCAL={
 'doubt':'VT035','forecast':'VT008','efr':'VT002','incident':'VT041','medical':'VT075',
 'talent':'VT076','esports':'VT076','planSupport':'VT077','later':'VT039',
 'priorFailure':'failure','grounds':'VT005'
}
PARTNERS={
 'technical':'prior_study','marketing':'nomination','analytics':'nomination',
 'management':'nomination','zagreb':'nomination','marketingLoad':'load',
 'financeLoad':'load','managementLoad':'load','internationalLoad':'load',
 'immitFile':'prior_study','immitMove':'return_progression','item':'load',
 'glasgow':'return_progression','cologne':'language','ebs':'nomination',
 'grenoblePrior':'prior_study','grenoble':'load','mannheim':'course_access',
 'mannheimPrior':'prior_study','ippLanguage':'language','ippAccess':'course_access',
 'portsmouth':'course_access','zagrebLoad':'load','visiting':'recognition',
 'tsbDate':'return_progression','breda':'nomination','rotterdam':'load',
 'groningen':'language','groningenMath':'prior_study','fallbackLisbon':'return_progression',
 'fallbackAntwerp':'return_progression','fallbackLouvain':'return_progression',
 'esstLoad':'recognition','madrid':'return_progression'
}
LEGACY={'technical':'JADS exchange Data Science Certificate','rotterdam':'Erasmus School of Economics','cologne':'Cologne'}
HOSTNAME={'fallbackLisbon':'Católica Lisbon','fallbackAntwerp':'University of Antwerp',
          'fallbackLouvain':'Louvain School of Management','breda':'BUas','visiting':'Tilburg CIS'}
def key(row):
    return tuple(row[k] for k in KEY)

def save(file,rows,fields=None):
    with file.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields or list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def baseline(t,out):
    # Replay only the projection consumed by targeted-01, without the five later boundaries.
    with TemporaryDirectory() as tmp:
        for table in ('routes','applications','audit_links','audit_limits','course_checks'):
            rows=[r for r in t[table] if r.get('batch')!='RA2' and not r.get('rule_id','').startswith('RA2.')]
            save(Path(tmp)/(table+'.csv'),rows)
        subprocess.run([sys.executable,'-B',str(rr.PRIOR/'check.py'),tmp,str(out)],check=True)

def host(x,route):
    i=x['id']
    name=HOSTNAME.get(i,x['provider'])
    if i in ('esstLoad','madrid'):
        name=route['route_name'].split(' · ')[-1]
    # Use the actual route intake as the anchor. The rule retains the source year separately.
    return (route['scope'],name,'outgoing' if i=='esstLoad' else x['direction'],route['intake'])

def extend(t,folder,side):
    read=lambda name:rr.read(folder/(name+'.csv'))
    data={table:read(table) for table in ('routes','providers','rules','applications','evidence','issues','decisions')}
    stock={key(r):r for r in data['providers']}
    existing={(k[0],k[1]):k for k in stock}
    prior={(key(r),r['test']):r for r in data['decisions']}
    idmap={r['id']:r for r in t['reconciliation_sources'] if r['role'][1]==side}
    for i,e in idmap.items():
        data['evidence'].append(dict(evidence_id=i,selector=e['role'],prior_ref='',
               **{k:e[k] for k in ('url','locator','checked_on','cycle','fact')}))
    routes=rr.index(t['routes'],'scope')
    for s,r in routes.items():
        if r['batch']=='RA2':
            data['routes'].append({k:r[k] for k in data['routes'][0]})
            k=(s,r['university'],'local',r['intake'])
            stock[k]=dict(zip(KEY,k),inventory_evidence=('LC36' if side=='C' else 'LR119'))
    local={k[0]:k for k in stock if k[2]=='local'}
    checks=defaultdict(list)
    refs={}
    for x in t['amendments']:
        i=x['id']
        refs[i]=[j for j in x['refs'].split('|') if j in idmap]
        require(refs[i],'Missing source from '+side+' for '+i)
        if i not in LOCAL and i not in PARTNERS:
            require(i in ('coverage','online','edition','quota','agreements','elective','groningenReduction') or
                    i.startswith(('autumn','spring')),'Unhandled amendment '+i)
            continue
        for s in x['scopes'].split('|'):
            if i=='esstLoad' and s=='N004.S82.host15':
                # Maastricht teaching at the home institution cannot be a host test.
                continue
            if i in LOCAL:
                k,test=local[s],LOCAL[i]
            elif i in LEGACY:
                k,test=existing[s,LEGACY[i]],PARTNERS[i]
            else:
                k,test=host(x,routes[s]),PARTNERS[i]
                stock.setdefault(k,dict(zip(KEY,k),inventory_evidence=refs[i][0]))
            checks[k,test].append(x)
    data['providers']=list(stock.values())
    grouped=defaultdict(list)
    for (k,test),items in checks.items():
        require(test in (TESTS if k[2]=='local' else HOST),'Test direction')
        ident='.'.join(x['id'] for x in items)
        ids=list(dict.fromkeys(i for x in items for i in refs[x['id']]))
        old=prior.get((k,test))
        if old:
            # Preserve the old decision in the historical reproduction and carry the proof forward.
            ids+=old['evidence_ids'].split('|')
            data['decisions'].remove(old)
        claim=' '.join(x['applies_if']+' '+x['clause'] for x in items)
        limit=' '.join(x['limit'] for x in items if x['limit'])
        trigger=' '.join(x['trigger'] for x in items if x['trigger'])
        if old:
            claim=old['reason']+' '+claim
            if old['issue_id']:
                issue=next(a for a in data['issues'] if a['issue_id']==old['issue_id'])
                limit+=' '+issue['consequence']
                trigger+=' '+issue['trigger']
        rid='TV2.'+ident+'.'+test+('.'+old['rule_id'] if old else '')
        issue_id=rid+'.limit' if limit else ''
        people=sorted({idmap[i]['role'] for i in ids if i in idmap})
        record=dict(zip(KEY,k),test=test,outcome='held' if limit else 'verified',evidence_ids='|'.join(ids),
             rule_id=rid,issue_id=issue_id,reason=claim,investigator='+'.join(people))
        data['decisions'].append(record)
        grouped[rid].append((record,items,limit,trigger))
    for rid,group in sorted(grouped.items()):
        record,items,limit,trigger=group[0]
        require(all((r['evidence_ids'],r['reason'],l,g)==(record['evidence_ids'],record['reason'],limit,trigger)
                    for r,_,l,g in group),'Lossy group '+rid)
        scopes='|'.join(sorted(r['scope'] for r,_,_,_ in group))
        lvl=min(x['level'] for x in items)
        source=idmap[record['evidence_ids'].split('|')[0]]
        row=dict.fromkeys(data['rules'][0],'')
        row.update(rule_id=rid,condition_id=rid,condition_type='information',subject=items[0]['subject'],
                condition=record['reason'],source_rule=record['reason'],source_url=source['url'],
                source_section=source['locator'],verified_on=source['checked_on'],cycle_basis=items[0]['cycle'],
                assessment='unverified' if limit else 'explicit',evidence_state='open' if limit else 'stated',
                stage=items[0]['stage'],planning_role='outline',decision_effect=limit or items[0]['example'],level=lvl)
        data['rules'].append(row)
        data['applications'].append(dict(rule_id=rid,scopes=scopes,evidence_ids=record['evidence_ids'],
                                         scope_basis='|'.join('RA2.'+x['id'] for x in items)))
        if limit:
            data['issues'].append(dict(issue_id=record['issue_id'],scopes=scopes,rule_ids=rid,
                question=limit,consequence=limit,trigger=trigger,owner='academic review',next_action=trigger,
                decision_effects='curriculum' if lvl=='A' else 'route',readings='',level=lvl))
    for table,rows in data.items():
        save(folder/(table+'.csv'),rows)
    return score(data,folder,local)

def score(data,folder,local):
    inventory={key(r) for r in data['providers']}
    require(len(inventory)==len(data['providers']) and set(local)=={r['scope'] for r in data['routes']},'Inventory mismatch')
    pending={k:set(TESTS if k[2]=='local' else HOST) for k in inventory}
    seen={}
    staff=set()
    apps={(s,r['rule_id']):r['evidence_ids'] for r in data['applications'] for s in r['scopes'].split('|')}
    holds={(s,rid,r['issue_id']) for r in data['issues'] for s in r['scopes'].split('|')
           for rid in r['rule_ids'].split('|') if r['trigger'] and r['consequence']}
    proofs={r['evidence_id'] for r in data['evidence'] if r['url'] and r['locator'] and r['checked_on']}
    rules={r['rule_id'] for r in data['rules']}
    require(all(r['inventory_evidence'] in proofs for r in data['providers']),'Missing inventory source')
    for r in data['decisions']:
        k=key(r)
        pending[k].remove(r['test'])
        staff.update(r['investigator'].split('+'))
        require(r['rule_id'] in rules and apps[k[0],r['rule_id']]==r['evidence_ids']
                and set(r['evidence_ids'].split('|'))<=proofs,'Unbound decision '+r['rule_id'])
        require((r['outcome']=='verified' and not r['issue_id']) or (r['outcome']=='held' and
                (k[0],r['rule_id'],r['issue_id']) in holds),'Missing hold')
        seen[k,r['test']]=(r['outcome'],r['reason'])
    gaps=[dict(zip(KEY,k),unbound_tests='|'.join(sorted(v))) for k,v in sorted(pending.items()) if v]
    save(folder/'unbound.csv',gaps,KEY+['unbound_tests'])
    print(folder.name,len(inventory),'paths,',len(seen),'paired positions,',Counter(a for a,b in seen.values()),
          len(gaps),'incomplete paths,',sum(map(len,pending.values())),'missing positions')
    require((local['N003.C78.ciS27'],'VT039') in seen and seen[local['N003.C78.ciS27'],'VT039'][0]=='held',
            'Lost the future CIS hold')
    return inventory,seen,staff

def audit_decisions(t,out):
    """Keep counts of observations, adjudications, grouped findings and rules separate."""
    decisions=rr.index(t['reconciliation'],'key')
    items=[r for r in t['reconciliation'] if r['source']=='unlinked']
    require(Counter(r['classification'] for r in items)==dict(omission=5,interpretation=1,
        duplicate=67,hold=25,outside=9,support=31),'Unexpected unlinked disposition')
    require({r['key'] for r in items if r['classification']=='omission'}==
            {'TH048','TH049','TH050','TH053','TH054'},'Missing outgoing loads')
    require(decisions['RH020']['classification']=='interpretation','Lost Cologne version correction')
    for item in decisions.values():
        require(all(item[k] for k in ('reason','action','reference')),'Missing rationale')
    facts=rr.index(t['amendments'],'id')
    families=defaultdict(list)
    for x in facts.values():
        families[x['finding']].append(x)
    findings=[]
    for k,rows in families.items():
        require(len({(r['level'],r['change']) for r in rows})==1,'Mixed finding '+k)
        scopes={s for r in rows for s in r['scopes'].split('|')}
        findings.append(dict(finding=k,level=rows[0]['level'],change=rows[0]['change'],
                        rules='|'.join('RA2.'+r['id'] for r in rows),affected_scopes=len(scopes),
                        cases='|'.join(sorted({i for r in rows for i in r['keys'].split('|')}))))
    require(Counter(r['level'] for r in findings)==dict(A=5,B=36,C=4),'Unexpected consequence counts')
    save(out/'findings.csv',findings)
    bound={k:set(x['scopes'].split('|')) for k,x in facts.items()}
    require(bound['groningenMath']=={'52-56.P52.rug'} and
            bound['groningen']=={'52-56.P52.rug','52-56.P52.iesd'},'Groningen programme leak')
    require(bound['madrid']=={'N004.S82.host08'} and 'N004.S82.incoming' not in bound['esstLoad'],'ESST direction')
    require(bound['fallbackLouvain']=={'52-56.P52.louvain'} and
            bound['fallbackAntwerp']=={'52-56.P52.antwerp'},'Misapplied SBE fallback')
    require(bound['later']=={r['scope'] for r in rr.read(out/'course_access.csv') if not r['code']},'Later course hold')
    for item in rr.read(out/'course_access.csv'):
        if not item['scope'].startswith('N003.C80.') or not item['code'] or item['subject']=='Research Seminar':
            continue
        require(sum(item['scope'] in bound[k] and item['code'] in x['subject']
                    for k,x in facts.items())==1,'CIS subject, term or destination mismatch')
    require(all(r['depth']=='boundary' and r['route_outcome']=='individual_assessment'
                for r in t['routes'] if r['batch']=='RA2'),'New unrestricted gate')
    history=rr.index(rr.read(rr.PRIOR/'recovery.csv'),'finding')
    recovery=[]
    for k,h in history.items():
        if h['review_recovery']=='full':
            continue
        target=decisions[k]['reference']
        report=sorted((r for r in t['reconciliation_reports'] if r['key']==k),key=lambda r:r['role'])
        sides=[]
        for r in report:
            ids=[z for z in r['evidence'].split('|') if z.startswith(r['role'])]
            require(ids,'No fresh evidence '+k)
            sides.append('|'.join(ids))
        require(len(sides)==2 and decisions[target]['classification']=='support','Independent recovery '+k)
        recovery.append(dict(finding=k,original=h['review_recovery'],case=target,
            investigation=sides[0],review=sides[1],decision=decisions[target]['reason'],limit=decisions[target]['action']))
    require(len(recovery)==6,'Missing known case')
    save(out/'rechecked.csv',recovery)
    require(all(decisions[k]['classification']=='hold' for k in
                ('VT003','VT004','VT040','VT074','VM001')),'Lost a provisional hold')

def outstanding(t,inventory,seen,out):
    routes=rr.index(t['routes'],'scope')
    todo=defaultdict(Counter)
    for r in routes.values():
        todo[r['programme_id']][r['depth']]+=1
    for k in sorted(inventory):
        row=todo[routes[k[0]]['programme_id']]
        local=k[2]=='local'
        row['local_paths' if local else 'provider_paths']+=1
        missing=0
        for test in TESTS if local else HOST:
            if (k,test) in seen:
                row[seen[k,test][0]]+=1
            else:
                row['missing_local' if local else 'missing_provider']+=1
                missing+=1
        row['incomplete_paths']+=bool(missing)
    cols='full boundary local_paths provider_paths verified held incomplete_paths missing_local missing_provider'.split()
    rows=[dict(programme=p,**{k:v[k] for k in cols}) for p,v in sorted(todo.items(),key=lambda e:int(e[0][3:]))]
    require(len(rows)==45 and sum(v['local_paths'] for v in rows)==1866,'Reviewed scope count')
    save(out/'remaining.csv',rows)

def main(export,out):
    require(not out.exists(),'Use a fresh destination')
    t={p.stem:rr.read(p) for p in export.glob('*.csv')}
    require(fingerprint(t)==rr.CURRENT,'Unexpected national projection')
    require(digest((export/'logic.json').read_bytes())=='12b1d261f2f6a192a88e77a6f05d08e459440430aecd00958f24d057dc125cf9','Changed logic')
    rr.ledger()
    rr.validate(t)
    baseline(t,out)
    audit_decisions(t,out)
    decisions=t['reconciliation']
    save(out/'candidate_scopes.csv',inventory(t))
    save(out/'resolved.csv',decisions)
    save(out/'unlinked_dispositions.csv',[r for r in decisions if r['source']=='unlinked'])
    save(out/'disagreements.csv',[r for r in decisions if
        len({(a['classification'],a['level']) for a in t['reconciliation_reports'] if a['key']==r['key']})>1])
    results=[extend(t,out/d,s) for d,s in [('collection','C'),('review','R')]]
    (a,c,p),(b,r,q)=results
    require(a==b and c==r and not p&q,'Independent evidence or coverage mismatch')
    outstanding(t,a,c,out)
    for file in ['findings.csv','rechecked.csv','unlinked_dispositions.csv','remaining.csv']:
        require((out/file).read_bytes()==(HERE/file).read_bytes(),'Published summary differs '+file)
    print('Reconciliation bindings passed. The separate production gate remains mandatory.')

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
