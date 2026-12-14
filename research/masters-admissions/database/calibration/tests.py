"""Synthetic tests only. No site access or live ledger writes."""
import copy
from calibration.control import *
def run(folder=P,topics=TOPICS,guard=None):
    def validate_batch(data,roster,logic,stage,preview=False):
        if guard:
            guard(data,logic)
        return evaluate(data,roster,logic,stage,preview,topics)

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
        add('routes',scope=p,depth='full',programme_id=p,university='Maastricht University',rio_code=r['rio_code'],
            programme_name=r['programme_name'],route_id='fixture',route_name='synthetic',intake='2027-09',
            applicant_scope='fictional',route_outcome='individual_assessment',basis='E')
        add('work',programme_id=p,status='submitted',collector='A',checked_on=day,inventory_evidence='E',catalogue_result='fixture',next_action='review')
    all_ids='|'.join(roster)
    add('rules',rule_id='F',condition_id='test',condition_type='information',subject='test',condition='fixture',
        source_rule='synthetic only',assessment='unverified',source_url=url,source_section='fixture article',
        verified_on=day,evidence_state='conflict',cycle_basis='unstated',stage='entry')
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
    metrics('review')
    for w in d['work']:w.update(status='reviewed_open',next_action='wait for new guidance')
    for p,h in validate_batch(d,roster,{},'pause',True).items():
        add('reviews',programme_id=p,reviewer='B',checked_on=day,inventory_check='checked',offline_pass='test',
            near_miss='test',uncertainty='test',source_check='test',corrections='academic=0 evidence=0 scope=0',decision='reviewed_open',fingerprint=h)
    validate_batch(d,roster,{},'five_stop')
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
    print('Five-programme submission and review with one shared issue passed. Thirteen invalid cases rejected.')
