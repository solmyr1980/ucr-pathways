"""Append the post-N004 decisions to the validated RA1 projection, never to signed inputs."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from repair import require, digest, fingerprint

ROOT = Path(__file__).resolve().parent
HERE = ROOT / 'audit/reconciliation-01'
PRIOR = ROOT / 'audit/targeted-01'
ROLES = ('BC','BR','LC','LR','MC','MR')
HANDOVER = 'fde63cfa07ccc27b0483466d7cab1163be23bb87259b5e10b389e50a96a85b2f'
BASE = '49c9e2c10ccaa704f2514d4adddbf7beadc8598d774bf6f607f374be7513ba9a'
CURRENT = "e478fbc017a78cd69c21252da01a2c7133f13364abdb60061fcb6a90e510fc01"
CATEGORIES = {'omission','interpretation','support','duplicate','outside','hold'}
# Only these explicitly confirmed reverse routes enter the projection.
BOUNDARIES = {
 'P67.rome': ('N001.P67.sep','management','2027-09','LUISS Management','First-year LUISS Management, Entrepreneurship and Innovation or International Management'),
 'P68.rome': ('N001.P68.sep','management','2027-09','LUISS Management','First-year LUISS Management, Entrepreneurship and Innovation or International Management'),
 'P66.zagreb': ('N001.P66.c','zagreb','unstated','ZSEM MBA','Current graduate MBA student at ZSEM, Strategic Management options subject to confirmation'),
 'P67.zagreb': ('N001.P67.sep','zagreb','unstated','ZSEM MBA','Current graduate MBA student at ZSEM, Supply Chain Management option'),
 'P67.ebs': ('N001.P67.sep','ebs','unstated','EBS','EBS master student, exact home programme and agreement unconfirmed'),
}

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    require(rows and all(None not in r and None not in r.values() for r in rows), 'Malformed '+str(p))
    return rows

def index(rows,k):
    obj={r[k]:r for r in rows}
    require(len(obj)==len(rows) and '' not in obj,'Duplicate or empty '+k)
    return obj

def verify_manifest(folder,name):
    entries=(folder/name).read_text().splitlines()
    if name=='results.sha256':
        listed={line.split('  ',1)[1] for line in entries}
        require(listed=={'roster.csv','amendments.csv','decisions.csv','context.csv'} |
                {'reports/'+role+suffix+'.csv' for role in ROLES for suffix in ('','-sources')},'Result manifest incomplete')
    for line in entries:
        sha,path=line.split('  ',1)
        require(digest((folder/path).read_bytes())==sha,'Evidence changed: '+path)

def ledger():
    require(digest((ROOT/'handover.json').read_bytes())==HANDOVER,'Review on another baseline')
    for folder,name in [(PRIOR,'inventories.sha256'),(PRIOR,'sources.sha256'),(HERE,'inventories.sha256'),(HERE,'results.sha256')]:
        verify_manifest(folder,name)
    roster=index(read(HERE/'roster.csv'),'key')
    original=index(read(PRIOR/'unlinked.csv'),'id')
    require(len(roster)==383 and {k for k,r in roster.items() if r['source']=='unlinked'}==original.keys()
            and len(original)==138,'Incomplete unlinked roster')
    for name,prefix in [('comparisons','S'),('host-reconciliation','H'),('local-reconciliation','L'),('esst-reconciliation','E')]:
        for n,r in enumerate(read(PRIOR/(name+'.csv')),1):
            require(roster[f'{prefix}{n:03}']['reference']==r['case'],'Lost comparison '+r['case'])
    missed={r['finding'] for r in read(PRIOR/'recovery.csv') if r['review_recovery']!='full'}
    limits={r['discrepancy_id'] for r in read(ROOT/'audit/residual-01/comparison/discrepancies.csv') if r['verdict']=='provisional'}
    require(missed=={k for k,r in roster.items() if r['source']=='recovery'} and len(missed)==6,'Recovery cases')
    require(limits=={k for k,r in roster.items() if r['source']=='discrepancies'} and len(limits)==5,'Provisional cases')
    evidence={r['id']:dict(id=r['id'],url=r['url'],locator=r['locator'],cycle=r['cycle'],checked_on=r['checked_on'],fact=r['decision'])
              for f in sorted((PRIOR/'records').glob('*.csv')) for r in read(f)}
    historical=set(evidence)
    decisions={}
    for role in ROLES:
        sources=read(HERE/'reports'/(role+'-sources.csv'))
        for e in sources:
            require(e['id'].startswith(role) and e['id'] not in evidence and all(e.values()) and
                    e['checked_on']=='2026-12-16' and urlsplit(e['url']).hostname, 'Invalid source '+e['id'])
            evidence[e['id']]=e
        rows=index(read(HERE/'reports'/(role+'.csv')),'key')
        require(rows.keys()=={k for k,r in roster.items() if r['area']==role[0]},'Incomplete return '+role)
        available=historical|{e['id'] for e in sources}|limits|missed
        for row in rows.values():
            require(set(row['evidence'].split('|'))<=available,'Invalid or cross-team citation '+role+' '+row['key'])
        decisions[role]=rows
    settled=index(read(HERE/'decisions.csv'),'key')
    require(roster.keys()==settled.keys(),'Missing adjudication')
    for k,item in settled.items():
        area=roster[k]['area']
        for d in [decisions[area+'C'][k], decisions[area+'R'][k], item]:
            require(d['classification'] in CATEGORIES and d['level'] in ('A','B','C') and all(d.values()),'Unclassified '+k)
        if item['classification']=='duplicate':
            canonical=item['reference']
            require(canonical in roster and settled[canonical]['classification']!='duplicate','Invalid duplicate '+k)
    changes=read(HERE/'amendments.csv')
    context=read(HERE/'context.csv')
    index(changes+context,'id')
    require(len(changes)==58 and len(context)==20,'Incomplete amendments')
    for row in context:
        require(set(row['refs'].split('|'))<=evidence.keys() and set(row['keys'].split('|'))<=roster.keys(),row['id'])
    affected=defaultdict(list)
    for x in changes:
        keys=x['keys'].split('|')
        require(set(keys)<=roster.keys() and x['level'] in ('A','B','C') and x['example'] and x['clause'],x['id'])
        require(all(e in evidence for e in x['refs'].split('|')) and bool(x['limit'])==bool(x['trigger']),x['id'])
        require(x['state']=='stated' or x['limit'],'Unqualified uncertainty '+x['id'])
        for k in keys:
            affected[k].append(x['id'])
    for k,r in settled.items():
        if r['classification'] in ('omission','interpretation'):
            require(k in affected,'Adjudicated change without amendment '+k)
    return roster,decisions,settled,changes,evidence,affected

def apply(t):
    require(fingerprint(t)==BASE,'RA1 projection changed before reconciliation')
    roster,decisions,settled,changes,evidence,affected=ledger()
    def add(table,**values):
        require(values.keys()<=t[table][0].keys(),'Unexpected '+table+' fields')
        t[table].append({k:values.get(k,'') for k in t[table][0]})
    def rid(k):
        return 'RA2.'+k
    sources={k for x in changes for k in x['refs'].split('|')}
    for k in sorted(sources):
        e=evidence[k]
        add('evidence',batch='RA2',evidence_id=rid(k),selector=k,
            **{field:e[field] for field in ('url','locator','checked_on','cycle','fact')})
    routes=index(t['routes'],'scope')
    by_id=index(changes,'id')
    for local,(parent,rule,year,partner,who) in BOUNDARIES.items():
        r=routes[parent]
        add('routes',**{k:r[k] for k in ['programme_id','university','programme_name','rio_code']},
            scope=rid(local),batch='RA2',depth='boundary',route_id=local,route_name=partner+' to Tilburg',
            intake=year,master_entry=year,applicant_scope=who,route_outcome='individual_assessment',
            basis=rid(by_id[rule]['refs'].split('|')[0]),restriction='Incoming partner nomination only. '+by_id[rule]['limit'],
            qualification='No direct entry from the bachelor. Check both institutions.',preparation='none',
            original_event='master',preparation_start='na',duration='na')
    routes=index(t['routes'],'scope')
    t['reconciliation']=[]
    for k,r in roster.items():
        left,right=[decisions[r['area']+suffix][k] for suffix in 'CR']
        t['reconciliation'].append(dict(key=k,area=r['area'],source=r['source'],item=r['reference'],
             investigator=left['classification'],reviewer=right['classification'],**{a:b for a,b in settled[k].items() if a!='key'},
             rules='|'.join(map(rid,affected[k]))))
    t['amendments']=changes
    t['reconciliation_context']=read(HERE/'context.csv')
    t['reconciliation_reports']=[dict(role=role,**row) for role in ROLES for row in decisions[role].values()]
    t['reconciliation_sources']=[dict(role=role,**r) for role in ROLES for r in read(HERE/'reports'/(role+'-sources.csv'))]
    updated=set()
    for x in changes:
        key=x['id']
        rule=rid(key)
        refs=x['refs'].split('|')
        e=evidence[refs[0]]
        second=next((evidence[k] for k in refs if evidence[k]['url']!=e['url']),{})
        add('provenance',rule_id=rule,original=key,evidence_ids='|'.join(map(rid,refs)),
            scope_basis=' / '.join([x['keys'],x['provider'],x['direction'],x['applies_if']]),source_hash=fingerprint(x))
        add('rules',rule_id=rule,batch='RA2',subject=x['subject'],stage=x['stage'],condition_id=key,condition_type=x['kind'],
            academic_clause=x['clause'],applies_if=x['applies_if'],cycle_basis=x['cycle'],value=x['value'],unit=x['unit'],
            operator=x['operator'],assessment='explicit' if x['state']=='stated' else 'unverified',evidence_state=x['state'],
            verified_on=e['checked_on'],source_url=e['url'],source_section=e['locator'],source_ids=rule,
            supporting_source_url=second.get('url',''),supporting_source_section=second.get('locator',''),
            decision_effect=' '.join(filter(None,[x['qualification'],x['limit']])),planning_role='evidence' if x['stage']=='application' else 'progression' if x['stage']=='remedy' else x['stage'])
        add('consequences',batch='RA2',kind='rule',local_id=key,level=x['level'],basis=x['example'])
        effects='curriculum' if x['level']=='A' else {'entry':'route','application':'proof','selection':'route'}.get(x['stage'],'progression')
        if x['limit']:
            add('issues',issue_id=rule+'.limit',question=x['subject']+' — '+x['limit'],decision_effects=effects,
                consequence=x['limit'],trigger=x['trigger'],owner='RA2',next_action=x['trigger'])
            add('consequences',batch='RA2',kind='issue',local_id=key+'.limit',level=x['level'],basis=x['limit'])
        for s in x['scopes'].split('|'):
            updated.add(routes[s]['programme_id'])
            add('applications',scope=s,rule_id=rule)
            if x['limit']:
                add('holds',scope=s,rule_id=rule,issue_id=rule+'.limit',decision_effects=effects)
    # Keep original keys and choice logic intact. Preserve replaced rows outside the operative view.
    current=index(t['rules'],'rule_id')
    t['superseded']=[]
    def amend(key,change,**fields):
        row=current[key]
        t['superseded'].append(dict(row,replaced_by=change))
        row.update(fields)
        proof=next(r for r in t['provenance'] if r['rule_id']==key)
        for k in change.split('|'):
            add('provenance',rule_id=key,original=k,evidence_ids='|'.join(map(rid,by_id[k]['refs'].split('|'))),
                scope_basis='Current qualification of '+proof['original']+' in RA2.'+k,source_hash=fingerprint(by_id[k]))
    amend('N001.P31.reverse','marketing|analytics',academic_clause='First-year English LUISS Marketing in 2026–27. Marketing Strategy, Management and Communication leads only to Marketing Management. Marketing Analytics and Data Science leads only to Marketing Analytics. See the destination-specific conditions.',
          verified_on='2026-12-16',source_url=evidence['TH001']['url'],source_section='Marketing call 2027–28 §3.1 p.6')
    for key,subject,clause in [
      ('N004.K.ielts','IELTS Academic or IELTS Online','Only the Academic and Online IELTS variants are listed, minimum 6.5. No separate component floor appears.'),
      ('N004.K.ieltsAge','IELTS Academic or IELTS Online validity','The IELTS result is valid for two years and must be submitted at application.')]:
        amend(key,'cologne',academic_clause=clause,subject=subject,accepted_evidence=subject,verified_on='2026-12-16',
              source_url=evidence['MC005']['url'],source_section=evidence['MC005']['locator'])
    amend('N001.P62.docs','immitFile',academic_clause=current['N001.P62.docs']['academic_clause']+' The consortium separately requests descriptions of all courses. Check RA2.immitFile before relying on a subset.',
          accepted_evidence='Degree record, grades, CV and motivation. Scope of the required course descriptions differs.',evidence_state='conflict',assessment='unverified',verified_on='2026-12-16')
    amend('52-56.P52X.GR.english','groningen',academic_clause='VWO-level English or a qualifying test. The Board may accept alternative evidence. FEB exempts holders of completed Dutch WO or HBO degrees from submitting a certificate. See RA2.groningen for its scope.',verified_on='2026-12-16')
    wording='Reasonable doubts about a language certificate which call English proficiency into question require provider verification. Reject it if unverifiable or fraudulent.'
    for key in ['N004.U.online','47-51.M.lang-verify','46.L-6303ac6af74c932c602a']:
        prefix=current[key]['academic_clause'].split('Doubt about authenticity')[0] if key=='N004.U.online' else ''
        amend(key,'doubt',academic_clause=prefix+wording,verified_on='2026-12-16')
    for r in t['register']:
        if r['programme_id'] in updated:
            r['next_action']+=' Check the dated RA2 amendments and holds, including the direction of partner study.'
    validate(t)
    result=fingerprint(t)
    require(result==CURRENT,"Reconciliation view changed")
    return result

def validate(t):
    for table,k in [('routes','scope'),('rules','rule_id'),('issues','issue_id'),('evidence','evidence_id')]:
        index(t[table],k)
    app={(r['scope'],r['rule_id']) for r in t['applications']}
    require(len(app)==len(t['applications']),'Duplicate application')
    changes=t['amendments']
    bound={(s,'RA2.'+r['id']) for r in changes for s in r['scopes'].split('|')}
    require({p for p in app if p[1].startswith('RA2.')}==bound,'Wrong scope')
    holds={(r['scope'],r['rule_id'],r['issue_id']) for r in t['holds'] if r['rule_id'].startswith('RA2.')}
    require(holds=={(s,'RA2.'+r['id'],'RA2.'+r['id']+'.limit') for r in changes if r['limit'] for s in r['scopes'].split('|')},'Lost hold')
    require(len(t['audit_links'])==298 and len(t['audit_limits'])==5,'Lost original findings')
    require(len(t['routes'])==1861+len(BOUNDARIES) and {r['scope'] for r in t['routes'] if r['batch']=='RA2'}<=
            {s for s,k in bound},'Unbound reverse route')
    require(len(t['reconciliation'])==383 and len(t['reconciliation_reports'])==766 and
            len(t['reconciliation_sources'])==816 and len(t['superseded'])==8,'Incomplete supporting material')
    ids={e['evidence_id'] for e in t['evidence'] if e['batch']=='RA2'}
    linked={r['rule_id']:set(r['evidence_ids'].split('|')) for r in t['provenance'] if r['rule_id'].startswith('RA2.')}
    for x in changes:
        evidence={'RA2.'+k for k in x['refs'].split('|')}
        require(evidence<=ids and linked.get('RA2.'+x['id'])==evidence,'Lost evidence '+x['id'])
    require(not {i['rule_id'] for i in t['rules']} & {'RA2.'+i['id'] for i in t['reconciliation_context']},'Context made operative')
    require(not {s for s,k in bound if k=='RA2.doubt'} & {s for s,k in app if k=='RA1.VT035'},'Duplicated certificate gate')
    for s,k in bound:
        if k in ('RA2.grenoblePrior','RA2.mannheimPrior','RA2.ippAccess','RA2.portsmouth'):
            require(s.startswith('N004.S84.') and s.endswith('X'),'Host leaked to another route')
    expected={'technical':{'N003.R79.exchange.feb','N003.R79.exchange.sep'},
              'fallbackLisbon':{'52-56.P53.dual'},'analytics':{'N001.P65.incoming.saa','N001.P65.incoming.sds'},
              'marketing':{'N001.P31.incoming.s'},'management':{'RA2.P67.rome','RA2.P68.rome'}}
    for k,scopes in expected.items():
        require({s for s,key in bound if key=='RA2.'+k}==scopes,'Direction or applicant leaked '+k)
    for r in t['rules']:
        if r['rule_id'] in ('N004.K.ielts','N004.K.ieltsAge'):
            require('Indicator' not in str(r),'Stale IELTS proof')
    for k,n in [('glasgow',31),('cologne',6),('elective',6),('later',7),('priorFailure',63),('medical',5),('esstLoad',22),('breda',6),('efr',4),('tsbDate',6)]:
        require(sum(key=='RA2.'+k for s,key in bound)==n,'Incomplete change '+k)
    for s,k in bound:
        if k=='RA2.elective':
            require(s.endswith('F27') and '.dh' not in s,'Inapplicable elective')
        if k.startswith(('RA2.autumn','RA2.spring')):
            require(s.startswith('N003.C80.') and s.endswith('S26' if 'autumn' in k else 'F27'),'Wrong course year')

def tests(t):
    for table,field,key in [('applications','rule_id','RA2.technical'),('holds','rule_id','RA2.analytics'),
                            ('routes','scope','RA2.P67.rome'),('evidence','evidence_id','RA2.MC005')]:
        try:
            validate(dict(t,**{table:[r for r in t[table] if r[field]!=key]}))
        except ValueError:
            continue
        raise ValueError('Missing record accepted: '+key)
    print('RA2 route, evidence and hold checks passed.')
