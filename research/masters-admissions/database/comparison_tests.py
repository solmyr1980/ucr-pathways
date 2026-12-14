"""Offline regression and synthetic matched-review checks. No published data writes."""
from copy import deepcopy
from calibration.tests import run as synthetic
import comparison as a
from comparison import check

def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('unsafe case accepted '+fn.__name__)

def fixture(d,logic):
    for r in d['routes']:
        prep=r['preparation']!='none'
        r.update(original_event='master',preparation_start='2027-02' if prep else 'na',
                 master_entry=r['intake'],duration='6 months' if prep else 'na',
                 timing_rules='F',qualification='Synthetic conditional target')
    for r in d['rules']:
        r.setdefault('value_role','')
    for q in d['issues']:
        q.setdefault('decision_effects','route')
        q.setdefault('readings','')
    a.guard(d,logic)

def run(roster,tables):
    historical={r['scope']:r for r in tables['routes'] if r['batch']!='N002'}
    check(len(historical)==911 and len({r['programme_id'] for r in historical.values()})==25,'scope census')
    for scope in ('P62.sgPrep','P66.cPrep','P67.sepPrep','P68.sepPrep'):
        r=historical['N001.'+scope]
        check(r['master_entry']=='2027-09' and r['preparation_start']=='unknown','misdated MSc')
    for scope in ('P63.pre','P64.pre','P31.prep.s','P65.prep.sds','P09.d0.prep.202709'):
        r=historical['N001.'+scope]
        check(r['preparation_start']=='2027-09' and r['master_entry']=='unknown','misdated preparation')
    r=historical['52-56.P54.prep']
    check((r['preparation_start'],r['master_entry'])==('2027-02','2027-09'),'lost sequence')
    links=a.c.ids(r['timing_rules'])
    for update in (dict(master_entry='2027-02'),dict(master_entry='2026-09'),dict(duration=''),
                   dict(original_event='master'),dict(master_entry='2027-14'),dict(timing_rules='unlinked')):
        reject(a.timing,dict(r,**update),links,True)
    for start,finish in zip(a.STAGES,a.STAGES[1:]):
        a.advance(start,finish)
    reject(a.advance,'collected','ultra_locked')
    reject(a.advance,'high_locked','comparison_stop')
    reject(a.advance,'comparison_stop','collected')
    def complete(d):
        ultra=deepcopy(d)
        for r in ultra['reviews']:
            r['reviewer']='C'
        pid=next(iter(roster))
        arms={'collection':(d,),'high':(d,{},{}),'ultra':(ultra,{},dict(U=dict(programmes=pid)))}
        a.independent(arms)
        reject(a.independent,dict(arms,ultra=arms['high']))
        pair=dict(high_ids='',ultra_ids='U',programmes=pid,impact='critical',verdict='ultra',verifier='D',evidence_ids='E')
        check(a.compare({'X':pair},arms,d)=={'ultra.critical':1},'missed critical correction')
        reject(a.compare,{},arms,d)
        reject(a.compare,{'X':pair,'Y':pair},arms,d)
        for update in (dict(verdict='both'),dict(evidence_ids='fake'),dict(verifier='B'),dict(impact='minor')):
            reject(a.compare,{'X':dict(pair,**update)},arms,d)
    synthetic(a.HOME,a.p.TOPICS,fixture,a.p.UNI,complete)
