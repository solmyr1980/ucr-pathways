"""Synthetic tests only. No site access or live ledger writes."""
import copy
from calibration.control import *
def run(folder=P,topics=TOPICS,guard=None,university='Maastricht University',complete=None):
    def validate_batch(data,roster,logic,stage,preview=False):
        if guard:
            guard(data,logic)
        return evaluate(data,roster,logic,stage,preview,topics,university)

    roster=index(read(folder/'plan.csv'),'programme_id')
    day='2026-12-14'
    d={k:[] for k in FIELDS}
    def add(table,**v):
        check(set(v)<=set(FIELDS[table]),'fixture columns')
        x=dict.fromkeys(FIELDS[table],'')|v
        d[table].append(x)
        return x
    url='https://example.org/fixture'
    add('evidence',evidence_id='E',url=url,locator='fixture article',checked_on=day,cycle='unstated',fact='synthetic only')
    for p,r in roster.items():
        add('routes',scope=p,depth='full',programme_id=p,university=university,rio_code=r['rio_code'],
            programme_name=r['programme_name'],route_id='fixture',route_name='synthetic',intake='2027-09',
            applicant_scope='fictional',route_outcome='individual_assessment',basis='E')
        add('work',programme_id=p,status='submitted',collector='A',checked_on=day,inventory_evidence='E',catalogue_result='fixture',next_action='review')
    all_ids='|'.join(roster)
    add('rules',rule_id='F',condition_id='test',condition_type='information',subject='test',condition='fixture',
        source_rule='synthetic only',assessment='unverified',source_url=url,source_section='fixture article',
        verified_on=day,evidence_state='conflict',cycle_basis='unstated',stage='entry')
    if university=='Tilburg University':
        for route in d['routes']:
            route['preparation']='none'
        d['rules'][0].update(planning_role='entry',decision_effect='Determine admission to the route')
    add('applications',rule_id='F',scopes=all_ids,evidence_ids='E',scope_basis='applies to fictional cases')
    add('issues',issue_id='I',scopes=all_ids,rule_ids='F',question='unpublished threshold?',consequence='withhold threshold',
        trigger='new guidance',owner='A',next_action='compare')
    for t in topics:
        add('coverage',scopes=all_ids,topic=t,outcome='unresolved' if t=='entry' else 'silent',
            rule_ids='F' if t=='entry' else '',evidence_ids='E',note='fixture')
    def metrics(phase):
        for k in [*roster,'wall','shared']:
            add('metrics',unit=k,session=phase,elapsed_minutes='1',source_visits='1',reused_sources='0',agents='1',notes='fixture')
    metrics('collect')
    validate_batch(d,roster,{},'five_review')
    if university=='Tilburg University':
        # Valid bridge from a different provider, tested before signing receipts.
        bridge=copy.deepcopy(d)
        bridge['routes'][0].update(preparation='external',route_outcome='bridge')
        target=bridge['routes'][0]['scope']
        bridge['rules'][0]['decision_effect']='Who can enter this preparation'
        for role,kind in [('outline','information'),('progression','conditional_outcome')]:
            bridge['rules'].append(dict(bridge['rules'][0],rule_id=role,condition_id=role,
                condition_type=kind,planning_role=role,stage='progression',condition=role,
                source_rule=role,evidence_state='stated',assessment='explicit',
                decision_effect='Describe the preparation' if role=='outline' else 'Recognise its award'))
            bridge['applications'].append(dict(bridge['applications'][0],rule_id=role,scopes=target))
        bridge['coverage']=[x for x in bridge['coverage'] if x['topic']!='progression']
        for route in bridge['routes']:
            active=route['scope']==target
            bridge['coverage'].append(dict(scopes=route['scope'],topic='progression',
                outcome='captured' if active else 'not applicable',evidence_ids='E',
                rule_ids='outline|progression' if active else '',note='fictional'))
        validate_batch(bridge,roster,{},'five_review')
        for field in ('entry','outline','progression'):
            broken=copy.deepcopy(bridge)
            next(x for x in broken['rules'] if x['planning_role']==field)['planning_role']='identity'
            try:
                guard(broken,{})
            except ValueError:
                continue
            raise AssertionError('missing bridge '+field)
    metrics('review')
    for w in d['work']:w.update(status='reviewed_open',next_action='wait for new guidance')
    for p,h in validate_batch(d,roster,{},'pause',True).items():
        add('reviews',programme_id=p,reviewer='B',checked_on=day,inventory_check='checked',offline_pass='test',
            near_miss='test',uncertainty='test',source_check='test',corrections='academic=0 evidence=0 scope=0',decision='reviewed_open',fingerprint=h)
    validate_batch(d,roster,{},'five_stop')
    if complete:
        complete(d)
    def reject(f):
        bad=copy.deepcopy(d);f(bad)
        try:validate_batch(bad,roster,{},'five_stop')
        except ValueError:return
        raise AssertionError('unsafe mutation passed')
    reject(lambda b:b['work'][0].update(programme_id='MA-999'))
    reject(lambda b:b['work'][0].update(status='reviewed'))
    reject(lambda b:b['evidence'][0].update(fact='changed'))
    reject(lambda b:b['metrics'].pop())
    reject(lambda b:b['coverage'].pop())
    reject(lambda b:b['issues'].clear())
    reject(lambda b:b['issues'][0].update(trigger=''))
    reject(lambda b:b['reviews'][0].update(reviewer='A'))
    reject(lambda b:b['applications'][0].update(scopes=next(iter(roster))))
    reject(lambda b:b['rules'][0].update(source_rule=''))
    reject(lambda b:b['rules'][0].update(source_url='https://example.org/broken'))
    reject(lambda b:b['rules'][0].update(choice_group_id='bad',option_id='alone'))
    reject(lambda b:b['reviews'].pop())
    if university=='Tilburg University':
        reject(lambda b:b['routes'][0].update(preparation='external'))
        reject(lambda b:b['routes'][0].update(route_outcome='bridge'))
        reject(lambda b:b['rules'][0].update(planning_role='internal'))
        reject(lambda b:b['rules'][0].update(decision_effect=''))
        reject(lambda b:b['rules'][0].update(planning_role='outline'))
        reject(lambda b:b['rules'][0].update(condition='Midterm weighting and resit schedule'))
        reject(lambda b:b['routes'][0].update(university='Maastricht University'))
    print('Roster submission and review with one shared issue passed. Invalid cases rejected.')
