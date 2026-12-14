"""Synthetic dry runs in memory. Never edits the queue or reaches a university."""
import sys, io, contextlib, copy, csv, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import manage as m
from common import csvread,read_sheet
from validate import need
from collections import Counter
def run():
    # The original worksheet, factual observations and frozen register must agree.
    orig=read_sheet(m.ROOT/'master_admission_requirements.xlsx')
    observed=csvread(m.ROOT/'test/observations.csv')
    need(len(m.unique(observed,'claim_id'))==261,'observation count')
    seen=set()
    for x in observed:
        m.check_url(x['official_url'],x['section'])
        for n,k in zip(x['production_rows'].split('|'),x['linked_keys'].split('|'),strict=True):
            row=orig[int(n)-2]
            need(row['programme_id']==x['programme_id'] and k=='/'.join(row[f] for f in ('route_id','intake','condition_id')),'broken evidence key')
            seen.add(int(n))
    need(seen==set(range(2,300)),'lost original condition')
    base=m.cat.Baseline()
    groups={t:g for g,ts in base.groups.items() for t in ts}
    pilot=m.PILOT
    need(base.groups[pilot]=={pilot} and base.members[pilot]=={'R20260821-2644'},'pilot scope changed')
    tables={k:[] for k in json.loads((m.O/'headers.json').read_text())}
    data=[]
    m.table=lambda name:tables[name]
    m.get_inputs=lambda:(base,data,[],m.cat.audit(base,data,[]),groups)
    records={m.rid(r):r for r in m.live(read_sheet(m.ROOT/'Admissions-Test.xlsx'))}
    m.condition_book=lambda:(records,[],{},records)
    def row(table,**kw):
        fields=json.loads((m.O/'headers.json').read_text())[table]
        need(kw.keys()<=set(fields),'fixture header')
        x=dict.fromkeys(fields,'')|kw
        tables[table].append(x)
        return x
    def reject(stage,error):
        try:m.state(stage,'test')
        except ValueError as exc:
            need(error in str(exc),(error,str(exc)))
            return
        raise AssertionError('Expected rejection '+error)
    reject('complete','premature')
    testday='2026-12-14'
    item=row('work',target_id=pilot,group_id=pilot,batch='trial',owner='A',status='working',updated_on=testday,next_action='resume')
    need(m.state('pilot_review','test')['next_group']==pilot,'lost continuation')
    tables['work'].append(dict(item))
    reject('pilot_review','duplicate')
    tables['work'].pop()
    reject('pilot_stop','no disposition')
    item.update(status='blocked',blocker='fixture',next_action='recheck')
    reject('pilot_stop','recheck_trigger')
    item['recheck_trigger']='next update'
    need(m.state('pilot_stop','test')['blocked']==[pilot],'lost blocker')
    # Exercise the actual review digest coupling using an existing research route and its own register row.
    target=next(x['target_id'] for x in read_sheet(m.cat.REGISTER,'Pilot links') if x['programme_id']=='MA-04')
    item.update(target_id=target,group_id=groups[target],status='accepted',blocker='',reviewer='B',review_ref='R',scopes='S')
    case={i:v for i,v in records.items() if i.startswith('MA-04/named-sociology/2027-09/')}
    need(case,'fixture route')
    common=dict(scan_id='trial',institution='Fixture',applicant_scope=m.cat.APPLICANT,intake=m.cat.PRIMARY,cycle='unstated',
                source_url='https://example.org/catalogue',source_section='Detail',verified_on=testday,evidence_ref='E0',rationale='test')
    empty=dict.fromkeys(m.cat.FIELDS,'')|common
    data.append(dict(empty,kind='scan',official_name='trial',expected_items='1',registry_keys=base.registry[target],disposition='detail'))
    lists=set()
    for i in sorted(base.members[target]):
        listing=base.cross[i]['listing_id']; lists.add(listing)
        data.append(dict(empty,kind='link',target_id=target,listing_id=listing,row_id=i,official_name='trial',position='1',disposition='matched',exceptions='fixture'))
    row('scopes',scope='S',programme_id='MA-04',target_id=target,listing_ids='|'.join(sorted(lists)),route_id='named-sociology',
        intake=m.cat.PRIMARY,applicant_scope='test',coverage_basis='fixture',verified_on=testday,issuer='test',owner='A',reviewer='B')
    for j,(key,r) in enumerate(case.items()):
        cid='E'+str(j)
        f=row('findings',capture_id=cid,fact_id='F'+str(j),kind='fixture',detail='fixture',condition_refs=key)
        row('captures',capture_id=cid,source_id='test',snapshot='test',checked_at=testday,evaluator='A',webpage_title='test',
            issuing_unit='test',requested_url=r['source_url'],final_url=r['source_url'],section='test',applicant_scope='test',
            intake=m.cat.PRIMARY,source_date='unstated',authority='test',access='test',claim_ids=key,factual_digest=m.fingerprint([f]))
    for topic in m.batch.TOPICS:
        row('coverage',scope='S',topic=topic,disposition='captured',condition_refs='|'.join(case),evidence_id='E0',
            reason='fixture',collector='A',reviewer='B',review='checked',review_ref='R')
    review=row('reviews',scope='S',review_ref='R',reviewer='B',checked_on=testday,official_comparison='fixture',positive='fixture',
               near_miss='fixture',exception='fixture',unresolved='fixture',corrections='fixture',decision='accept')
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream):m.state('continue','test',True)
    for line in stream.getvalue().splitlines():
        kind,k,h=line.split()
        if kind=='target':item['digest']=h
        if kind=='scope':review['digest']=h
    need(m.state('continue','test')['status']=={'accepted':1},'review rehearsal')
    review['reviewer']='A'
    reject('continue','wrong receipt')
    review['reviewer']='B'
    tables['coverage'][0]['reason']='changed'
    reject('continue','stale review')
    tables['coverage'].pop()
    reject('continue','incomplete scope')
    print('PASS. Observation coverage, pilot transfer, pause, independent receipt, changed evidence and incomplete coverage.')
if __name__=='__main__':run()
