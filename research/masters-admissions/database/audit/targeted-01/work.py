"""Materialise bounded paired determinations. Never infer a decision from keyword coverage."""
import csv
from collections import defaultdict
from pathlib import Path
from coverage_gate import FIELDS, HOST, KEY, TESTS

DB=Path(__file__).resolve().parents[2]

def save(folder,name,rows,fields=None):
    if fields is None:
        with (DB/'production/N003/collection'/name).with_suffix('.csv').open() as f:
            fields=next(csv.reader(f))
    with (folder/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def build(out,routes,records,labels,checks,prior):
    signed=defaultdict(set)
    for a in prior:
        if a['rule_id'].startswith('RA1.'):
            signed[a['scope']].add(a['rule_id'][4:])
    if sum(map(len,signed.values()))!=244:
        raise ValueError('Historical links changed')
    cis={r['scope'] for r in checks}
    if len(cis)!=18:
        raise ValueError('Changed MA-80 roster')
    cis.update('N003.C78.ci'+s for s in ['S26','F27','S27'])
    courses=[]
    for scope in sorted(cis):
        r=routes[scope]
        start=r['preparation_start']
        codes={'2026-09':['800547','800550','840094','895001'],
               '2027-02':['800957','800892','840123','800956']}.get(start,[])
        designation=scope.split('.')[-1][:2]
        group='named track, verify assignment' if designation in {'bc','cc','nm'} else 'feeder membership unproven from destination'
        for i,subject in enumerate(['Statistics','Methodology','Academic English','Research Seminar']):
            a,b,code='','',''
            if codes:
                code=codes[i]+'-B-6'
                a='CIS-%03d'%((2 if start=='2026-09' else 7)+i)
                b='RL%03d'%((1 if start=='2026-09' else 7)+i)
                if not all(code in records[k]['decision'] for k in [a,b]):
                    raise ValueError('Course code mismatch '+code)
            courses.append(dict(scope=scope,start=start,destination=r['master_entry'],subject=subject,
                code=code,collection=a,review=b,condition=group,
                decision='CIS pre-master BDM/CC/NMD only' if code else 'Recheck 2027–28 course before advice'))
    save(out,'course_access',courses,list(courses[0]))
    for role,review in [('collection',False),('review',True)]:
        d=out/role
        d.mkdir()
        save(d,'routes',[{k:v for k,v in r.items() if k!='batch'} for r in routes.values()])
        evidence=[]
        for k,r in records.items():
            if labels[k]!=role:
                continue
            evidence.append(dict(evidence_id=k,url=r['url'],locator=r['locator'],checked_on=r['checked_on'],
                cycle=r['cycle'],selector=r['provider']+' / '+r['direction'],fact=r['decision'],prior_ref=''))
        save(d,'evidence',evidence)
        inventory={}
        decisions={}
        rules={}
        issues={}
        applications=defaultdict(set)
        refs={}
        def path(s,p,direction,cohort,k):
            key=(s,p,direction,cohort)
            if labels[k]!=role or routes[s]['programme_id'] not in records[k]['programmes'].split('|'):
                raise ValueError((role,s,k))
            inventory.setdefault(key,dict(zip(KEY,key),inventory_evidence=k))
            return key
        def record(key,test,ids,claim,hold='',trigger='',level='B',state='stated'):
            s=key[0]
            rr=[records[i] for i in ids]
            if any(labels[i]!=role or routes[s]['programme_id'] not in records[i]['programmes'].split('|') for i in ids):
                raise ValueError((s,ids))
            if (key,test) in decisions or (test not in (TESTS if key[2]=='local' else HOST)):
                raise ValueError((key,test))
            first=rr[0]
            rid='TV1.'+ids[0]+'.'+test
            issue=rid+'.limit' if hold else ''
            rule=dict(rule_id=rid,condition_id=rid,condition_type='information',subject=first['provider']+' / '+test,
                condition=claim,source_rule=claim,assessment='explicit' if state=='stated' else 'unverified',
                source_url=first['url'],source_section=first['locator'],verified_on=first['checked_on'],
                evidence_state=state,cycle_basis=first['cycle'],stage='entry',planning_role='outline',
                decision_effect=hold or first['effect'],level=level)
            if rules.setdefault(rid,rule)!=rule or refs.setdefault(rid,'|'.join(ids))!='|'.join(ids):
                raise ValueError('Inconsistent decision '+rid)
            applications[rid].add(s)
            if hold:
                issues[issue]=dict(issue_id=issue,rule_ids=rid,question=hold,consequence=hold,
                    trigger=trigger,owner='academic review',next_action=trigger,decision_effects='preparation' if test=='VT039' else 'route',level=level)
            decisions[key,test]=dict(zip(KEY,key),test=test,outcome='held' if hold else 'verified',
                evidence_ids=refs[rid],rule_id=rid,issue_id=issue,reason=claim,investigator=role+'.'+ids[0].rstrip('0123456789-'))
        for s,r in routes.items():
            key=path(s,r['university'],'local',r['intake'],'RL017' if review else 'CSH001')
            target=signed[s]
            if 'VT002' in target:
                record(key,'VT002',['RLS001','RLS002'] if review else ['CSH017'],
                    'Where the applicant can reasonably be expected to remedy an entry shortfall under WHW 7.30b or 7.30c within a reasonable period, offer an opportunity to do so. No particular package is guaranteed.')
            if 'VT075' in target:
                record(key,'VT075',['RL110','RL111'] if review else ['CSX003','CSX005'],
                    'For 2026–27 JADS pre-master assessment, request an evidenced disability or chronic illness adjustment from the dean. Standard adjustments are delegated and nonstandard cases go to the Board.',
                    'No automatic extension.','Verify the preparation year and individual decision.','C')
            if 'VT076' in target:
                record(key,'VT076',['RL105','RL106','RL107'] if review else ['CSX007','CSX008','CSX009','CSX010','CSX011','CSX012'],
                    'Annual recognition requires qualifying Tilburg enrolment and a recognised activity such as eligible sport, rowing, entrepreneurship, officiating, coaching, arts or esports.',
                    'No automatic status from participation. Resolve competition hours for esports.','Verify annual recognition, registration and controlling wording.','C')
            if 'VT077' in target:
                record(key,'VT077',['RL108','RL109'] if review else ['CSX013'],
                    'Notify the coordinator within ten working days of recognition. Agree a plan with the coordinator and Dual Career Officer including progress, graduation, schedules, conflicts and measures.',
                    'The plan cannot by itself award a new attempt or override faculty deadlines.','Verify the causal link and individual measures under the local rules.','C')
            if s.startswith('N003.R79.exchange.'):
                k=path(s,'JADS exchange Data Science Certificate','incoming','spring pattern','RL066' if review else 'TV001')
                record(k,'prior_study',['RL066','RL067'] if review else ['TV001','SP38'],
                    'Require technical bachelor enrolment, a relevant foundation year and 15 EC combined in maths and statistics with 5 in each. Apply the specific course checks separately.',
                    'Do not infer technical status from quantitative coursework.','Confirm eligible degrees and reconcile the individual JBP requirements.','A')
                record(k,'load',['RL068','RL069'] if review else ['SP39'],
                    'Select at least four of five 6 EC subjects with approval. All five must be passed for the certificate.',level='A')
            if 'VT005' in target:
                record(key,'VT005',['RL017','RL018','RL019','RL020','RL021'] if review else ['CSH001','CSH002','CSH004','CSH005','CSH006','CSH007','CSH008'],
                    'Check non-Dutch nationality and any applicable study-status condition separately from the degree. For English instruction assess English-medium prior education, IB English A Language and Literature certification or a qualifying secondary diploma under the list.',
                    'Do not promise a waiver based on degree label or country alone.','Confirm the institution accepts the specific evidence and applicable version.')
            if 'VT035' in target:
                record(key,'VT035',['RL022'] if review else ['CSH010'],
                    'For covered international applicants whose certificate gives reasonable cause to doubt English proficiency, seek provider verification. Reject proof that is unverifiable or fraudulent.')
            if 'VT008' in target or s in cis:
                record(key,'VT008',['RL024'] if review else ['CSH011'],
                    'When admission depends on successful completion of assigned preparation for a covered international applicant, the institution must assess expected success in advance.')
            if 'VT009' in target:
                record(key,'VT009',['RL070','RLS003','RLS004'] if review else ['SP36','TV003'],
                    'September 2027 AI Engineering at JADS then TU/e uses separate registration and individual admission. Tailored 30 EC preparation is advertised. No February intake or automatic switch established.',
                    'Do not promise transfer or the tailored package.','Individual confirmation of track admission and preparation.')
            if 'VT010' in target:
                record(key,'VT010',['RL071'] if review else ['SP37'],
                    'A stronger engineering background such as computing, data science or AI is recommended. Do not convert examples into required credits.',level='A')
            if 'VT037' in target:
                record(key,'VT037',['RL031'] if review else ['CIS-028','CIS-029'],
                    'For 2026–27 master exemptions the ceiling is 12 EC. Exclude the admission qualification, final work and internship.',
                    'No automatic reduction or assumption that the ceiling applies to pre-master study.','Verify the specific unit, applicable appendix, year and Exam Board ruling.')
            if 'VT041' in target:
                record(key,'VT041',['RL114','RL115'] if review else ['CIS-040','CIS-041'],
                    'For an eligible 2026–27 TSHD assessment incident outside the examinee’s responsibility, the Board can replace or change an assessment or allow time on the spot.',
                    'No ordinary extra attempt or extension.','Verify assessment jurisdiction, incident, applicable year and Board decision.','C')
            if s.startswith(('52-56.P52.tue','52-56.P54.tue')):
                econ=r['programme_id']=='MA-52'
                k=path(s,'TU/e IAM','feeder','before 2027-09',('RHT001' if econ else 'RHT003') if review else ('MH035' if econ else 'MH040'))
                record(k,'recognition',['RHT001' if econ else 'RHT003'] if review else ['MH035' if econ else 'MH040'],
                    'The receiving list includes successful completion of TU/e Industrial and Applied Mathematics preparation.')
                record(k,'return_progression',['RHT002' if econ else 'RHT004'] if review else ['MH039' if econ else 'MH044'],
                    'Supply both transcripts, proof of pre-master enrolment and a university completion statement.')
                record(k,'prior_study',['RHT007','RHT008','RHT014'] if review else ['EIN05','EIN02','EIN16'],
                    'The common mathematics requirement is only a floor. The IAM faculty applies stricter conditions.',
                    'No assurance that VWO B or a test alone suffices.','Obtain the individual TCW decision for the actual degree and specialisation.','A')
                record(k,'nomination',['RHT005'] if review else ['EIN02'],
                    'A relevant Dutch WO bachelor is within general scope.',
                    'No automatic admission from LAS.','Specific departmental assessment of the individual transcript.')
                record(k,'load',['RHT011','RHT012'] if review else ['EIN03','EIN15'],
                    'The usual September start and six to twelve months for 30 credits require a start before the target Maastricht September intake.',
                    'Exact timing depends on the individual schedule.','Check completion and evidence date against the receiving start.')
                record(k,'language',['RHT010','RHT016','RHT017'] if review else ['EIN07','EIN10','EIN11','EIN12','EIN13','EIN14'],
                    'The separate four-year English-taught HBO exception does not cover a three-year WO degree. The 2027–28 test list is too late for earlier preparation.',
                    'Withhold the applicable test threshold for the earlier cohort.','Retrieve the edition for the year of preparation.')
                record(k,'course_access',['RHT013'] if review else ['EIN15'],
                    'The named integrated HBO and internal TU/e routes do not by themselves establish external UCR course access.',
                    'No external access inferred.','Written faculty approval identifying the specific units and semester.')
            if s in cis:
                start=r['preparation_start']
                if start=='2027-09':
                    # The next catalogue is not established by either 2026–27 list.
                    continue
                ids=[c[role] for c in courses if c['scope']==s]
                record(key,'VT039',ids,'Each of the four core course records restricts participation to the BDM, CC or NMD CIS pre-master cohort. The destination alone cannot establish that status.',
                       'Withhold standalone access and any placement inferred solely from the eventual degree.',
                       'Verify the assigned preparation cohort or obtain an explicit exception for this subject and semester.')
            if s.startswith('N004.S84.') and s.endswith('K'):
                k=path(s,'Cologne','joint','2027-28 proposal','RH001' if review else 'MH001')
                record(k,'prior_study',['RH005','RH006','RH007','RH009'] if review else ['MH004','MH005','MH006'],
                    'The proposed subject profile requires 15 EC political science and 10 EC across quantitative analysis, statistics and programming, with at least 5 of those 10 in statistics or quantitative analysis.',
                    'Withhold final qualification and individual module allocation.','Approved admission rules and assessed module evidence.','A')
                record(k,'load',['RH012','RH013','RH027'] if review else ['MH016','MH019','MH020'],
                    'The current programme overview and the Maastricht-first material give opposite orders.',
                    'Withhold the first host, subsequent transfer and course schedule.','A concordant joint study plan for the intake.',state='conflict')
            if s.startswith('52-56.P54.dpm'):
                k=path(s,'Erasmus School of Economics','feeder','before 2027-09','RH085' if review else 'MH022')
                record(k,'nomination',['RH085','RH087'] if review else ['MH022','MH023'],
                    'The indicative matrix shows No for UCR in Econometrics and Management Science. The preparatory exception in other rows does not extend to UCR.',
                    'Withhold both a supported ordinary entry recommendation and a categorical refusal.','An individual board decision or revised UCR matrix entry.')
        save(d,'rules',rules.values())
        save(d,'applications',[dict(rule_id=k,scopes='|'.join(sorted(v)),evidence_ids=refs[k],
            scope_basis=rules[k]['condition']) for k,v in applications.items()])
        for item in issues.values():
            item['scopes']='|'.join(sorted(applications[item['rule_ids']]))
        save(d,'issues',issues.values())
        save(d,'providers',inventory.values(),KEY+['inventory_evidence'])
        save(d,'decisions',decisions.values(),FIELDS)
        missing=[]
        for key in inventory:
            tests=TESTS if key[2]=='local' else HOST
            gaps=[test for test in tests if (key,test) not in decisions]
            if gaps:
                missing.append(dict(zip(KEY,key),unbound_tests='|'.join(gaps)))
        save(d,'unbound',missing,KEY+['unbound_tests'])
        print(role,len(evidence),'observations,',len(decisions),'bounded decisions,',len(missing),'paths without full test coverage')
