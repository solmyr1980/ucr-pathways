"""Reproducible retrospective triage. Neither text hits nor missing hits decide eligibility."""
import re
from collections import defaultdict

# Each test asks about a separate academic decision. Patterns locate evidence for inspection.
TESTS = {
 'VT002': (r'7\.30[be]|reasonable (period|time)|opportunity to (cure|remedy|make up)', 'Check whether timely remedy must be offered separately from choice of package.'),
 'VT005': (r'Code.{0,12}5\.8a?|English A Language|international student definition|Code.{0,60}exempt','Establish Code population, local test and actual exemption ground separately.'),
 'VT008': (r'expected to (succeed|complete)|feasibil|success forecast|prospect of success','Check the advance forecast where a preparatory step is required.'),
 'VT009': (r'speciali[sz]ation|track|dual degree|joint programme','Compare the dated catalogue to current track announcements and starts.'),
 'VT010': (r'recommend|advis(ed|able)|stronger background','Check for track-specific subject advice separate from minimum requirements.'),
 'VT035': (r'unverifiable|verify.{0,45}certificat|certificate.{0,60}verif','Verify doubtful proof separately from ineligibility.'),
 'VT037': (r'exempt.{0,60}(ceiling|cap|maximum|12 EC)|12 EC.{0,50}exempt|shortened programme','Check reduction authority, exclusions and applicable ceiling.'),
 'VT039': (r'pmCohort|visiting student|guest student|bijvak|contract education|individual course|standalone','Check actual course access and cohort limits before recommending individual study.'),
 'VT041': (r'irregularit|replacement (exam|assessment)|not attributable','Distinguish incident remedies from extra attempts and extensions.'),
 'VT075': (r'disabil|impairment|adjustment|exam(ination)? facilit','Confirm status, authority and scope of adjustments.'),
 'VT076': (r'dual.career|top sport|elite sport|IQONIC','Check qualifying status under the applicable annual rules.'),
 'VT077': (r'ten working days|10 working days|dual career officer','Check notification, study plan and actual relief separately.'),
 'host': (r'nominat|exchange|mobility|joint degree|dual degree|host university|partner (university|institution)|double degree','Reconcile every sending, receiving and returning decision by direction and cohort.'),
 'failure': (r'failed|previous failure|prior attempt|unsuccessful|loss of examination|withdrawal','Check prior attempts, exclusions across programmes and the applicable cohort.'),
}
# Priority follow-up based on the named routes and source families in the signed record.
FOCUS = {
 '46':'Trace Breda, Fontys and Zuyd recommendations separately from destination recognition.',
 '52':'Separate Antwerp admissions from the incoming Maastricht exception and concurrent preparation.',
 '53':'Separate Lisbon outbound selection from the dated reverse 60 EC condition.',
 '54':'Verify TU/e and Erasmus preparatory access separately from Maastricht acceptance.',
 '57':'Check LUISS selection and recognition independently of TiSEM.',
 '61':'Use Ghent only for language terminology. Verify visiting rights and Tilburg exemptions locally.',
 '62':'Reconcile IMMIT partner entry and progression at Aix and Turku.',
 '66':'Resolve Zagreb direction and prior withdrawal before advising on the MBA.',
 '67':'Resolve EBS and EDHEC availability before applying nomination or score conditions.',
 '68':'Check EDHEC and LUISS by agreement, intake and direction.',
 '77':'Check CLMCE consortium admission separately from local and pre-sessional English progression.',
 '78':'Apply RA1. Separate research reduction from pre-master credits and CIS enrolment.',
 '79':'Apply RA1. Separate September AI advice from ordinary DSBE, exchange and guest access.',
 '80':'Check the same CIS courses as VT039. Separate WU allocation, Digital Health and visiting access.',
 '82':'Retain the 23 host corrections. Check each option including reverse mobility independently.',
 '84':'Keep Cologne selection, prior failure and UM fallback separate from other exchange options.',
 '85':'Do not infer access to the exchange minor from destination eligibility.',
}

def screen(t):
    routes = {r['scope']:r for r in t['routes']}
    rules = {r['rule_id']:r for r in t['rules']}
    apps = defaultdict(lambda:defaultdict(set))
    for a in t['applications']:
        apps[routes[a['scope']]['programme_id']][a['rule_id']].add(a['scope'])
    patterns = {k:re.compile(v[0],re.I) for k,v in TESTS.items()}
    hits = {k:{i for i,r in rules.items() if regex.search(r['academic_clause'])}
            for k,regex in patterns.items()}
    source = defaultdict(set)
    for x in t['provenance']:
        source[x['rule_id']].update(x['evidence_ids'].split('|'))
    flags = []
    for r in t['register']:
        pid = r['programme_id']
        if not pid:
            continue
        if r['status']=='excluded':
            assert pid=='MA-56' and not apps[pid] and r['inventory_evidence']
            flags.append(dict(programme_id=pid,test='closure',signal='excluded',rule_ids='',
                              evidence_ids=r['inventory_evidence'],scope_count='0',action=r['next_action']))
            continue
        assert apps[pid] and r['status']=='reviewed_open'
        for key,(_,action) in TESTS.items():
            found = sorted(hits[key].intersection(apps[pid]))
            scopes = {s for k in found for s in apps[pid][k]}
            if key=='host':
                action += ' '+FOCUS.get(pid[3:],'Verify the provider inventory before ruling out other pathways.')
            if key=='VT039' and pid=='MA-80':
                found = sorted(set(found)|{'N003.C80.pmCohort'})
                scopes.update(apps[pid]['N003.C80.pmCohort'])
                action = 'Check all 18 shared Seminar bindings against VT039. Withhold standalone access to the other three subjects and any inference for Digital Health.'
            flags.append(dict(programme_id=pid,test=key,signal='candidate' if found else 'no_text_match',
                rule_ids='|'.join(found),evidence_ids='|'.join(sorted({i for k in found for i in source[k]})),
                scope_count=str(len(scopes)),action=action))
    assert len(flags)==45*len(TESTS)+1 and len(routes)==1856
    assert len(apps['MA-80']['N003.C80.pmCohort'])==18
    t['screening']=flags

def overlaps(t, changes):
    """Trace shared primary authorities without extending their adjudicated scope."""
    index = defaultdict(set)
    evidence = {r['evidence_id']:r['url'] for r in t['evidence']}
    for row in t['provenance']:
        for eid in row['evidence_ids'].split('|'):
            index[row['rule_id']].add(evidence[eid])
    routes = {r['scope']:r['programme_id'] for r in t['routes']}
    linked = defaultdict(lambda:defaultdict(set))
    for a in t['applications']:
        for u in index[a['rule_id']]:
            linked[u][routes[a['scope']]].add(a['rule_id'])
    out = []
    for c in changes:
        for u in c['official_url'].split('|'):
            for pid,keys in sorted(linked[u].items()):
                if any(s.startswith('N003:routes:C'+pid[3:]+'.') for s in c['affected_routes'].split('|')):
                    continue
                out.append(dict(programme_id=pid,test=c['discrepancy_id'],url=u,
                    rule_ids='|'.join(sorted(keys)),status='check_applicability'))
    t['shared_sources']=out
    t['course_checks']=[dict(scope=a['scope'],rule_id=a['rule_id'],related='RA1.VT039',
        limit='Seminar evidence alone cannot establish standalone access to Academic English, Methodology or Statistics. Check actual cohort and catalogue year before advice.')
        for a in t['applications'] if a['rule_id']=='N003.C80.pmCohort' and routes[a['scope']]=='MA-80']
    assert len(t['course_checks'])==18
    next(r for r in t['register'] if r['programme_id']=='MA-80')['next_action'] += ' Check course_checks before individual course advice.'
