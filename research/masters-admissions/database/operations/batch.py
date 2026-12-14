"""Event replay and coverage gates. Demo data are hypothetical, each task tests one question.
No command here can mark a register row as collected or start research.
"""
from pathlib import Path
import sys,collections,copy,hashlib,json,csv,subprocess
HOME=Path(__file__).resolve().parent
OP=HOME
sys.path.insert(0,str(OP.parent/'test'))
from common import *
from validate import need,check_url
TOPICS='identity applicant entry academic logic workload documents language selection timing enrolment remedies evidence'.split()
# A source-backed coverage assertion is separate from the conditions themselves.
def coverage(expected,items,source_ids,independent=True):
    need(expected,'empty scope')
    universe={(s,t) for s in expected for t in TOPICS}
    found=set()
    for r in items:
        key=(r['scope'],r['topic'])
        need(key in universe and key not in found,'unassigned or duplicate coverage cell')
        found.add(key)
        need(r['disposition'] in ['captured','explicit absence','silent','not applicable','open'],'invalid disposition')
        need(r['reason'] and r['evidence_id'] in source_ids,'missing or unknown evidence')
        if r['disposition']=='captured':need(r['condition_refs'],'missing condition references')
        if r['disposition']=='open':need(r['blocker'] and r['next_action'],'untracked gap')
        if independent:need(r['collector'] and r['reviewer'] and r['collector']!=r['reviewer'] and r['review']=='checked' and r['review_ref'],'independent verification missing')
    need(found==universe,'incomplete scope by topic')
    return 'open' if any(r['disposition']=='open' for r in items) else 'documented'
def replay(queue,events,receipts):
    q={x['task']:dict(x,status='queued',worker='',reviewer='',work_ref='',review_ref='',blocker='',next_action='assign') for x in queue}
    need(len(q)==len(queue)==len({x['target_id'] for x in queue}),'duplicate assignment or target')
    busy={}; seen=set()
    for i,e in enumerate(events,1):
        need(int(e['sequence'])==i and e['task'] in q,'sequence gap or unknown work')
        need(e['event_id'] not in seen,'duplicate event')
        seen.add(e['event_id'])
        x=q[e['task']];g=x['review_group_id'];s=x['status'];a=e['actor'];action=e['event']
        need(a and e['when'] and e['note'],'anonymous or undocumented event')
        if action=='claim':
            need(s=='queued' and (g not in busy or busy[g]==a),'double assignment or split group')
            busy[g]=a;x.update(status='working',worker=a,next_action='capture evidence')
        elif action=='submit':
            need(s=='working' and a==x['worker'] and e['ref'] and e['digest'],'collector or submission invalid')
            x.update(status='review',work_ref=e['ref'],digest=e['digest'],next_action='independent comparison')
        elif action in ['accept','block']:
            need(s=='review' and a!=x['worker'],'reviewer must be independent')
            k=e['ref'];need(k in receipts,'missing review receipt')
            r=receipts[k]
            need(r['scope']==x['scope'] and r['digest']==x['digest']==e['digest'] and r['reviewer']==a and r['work_ref']==x['work_ref'],'stale, invalid or wrong-scope review')
            need(action==r['decision'],'review outcome mismatch')
            if action=='block':need(e['blocker'] and e['next_action'],'untracked blocker')
            if action=='accept':need(not e['blocker'] and not e['next_action'],'cannot accept open item')
            x.update(status='accepted' if action=='accept' else 'blocked',reviewer=a,review_ref=k,blocker=e['blocker'],next_action=e['next_action'])
        elif action=='reopen':
            need(s in ['accepted','blocked'] and e['ref'] and e['next_action'],'reopening requires a trigger')
            x.update(status='queued',worker='',reviewer='',blocker='',next_action=e['next_action'])
            if not any(z['review_group_id']==g and z['status'] in ['working','review'] for z in q.values()):busy.pop(g,None)
        else:raise ValueError('unknown event')
    return list(q.values())
def run():
    global OP
    import tempfile
    scratch=tempfile.TemporaryDirectory()
    OP=Path(scratch.name)
    queue=[]; receipts={};events=[]
    pick='B04-01 B07-02 B08-03 B22-02 B28-01 B32-06 N41-01 N42-01 N43-01 N44-02 B45-01'.split()
    ids={v['programme_id']:v['target_id'] for v in read_sheet(P/'population/Admissions-Register.xlsx','Pilot links')}
    groups={v['target_id']:v['review_group_id'] for v in read_sheet(P/'population/Admissions-Register.xlsx','Register')}
    cases={v['case_id']:v for v in csvread(P/'verification/candidate_cases.csv')}
    for k in pick:
        v=cases[k];p=v['programme_id'];t=ids[p]
        queue.append(dict(task='TEST-'+p,target_id=t,review_group_id=groups[t],scope=k,question=v['question'],pilot=p,digest=''))
        work='|'.join('/'.join([p,v['route_id'],v['intake'],j]) for j in v['condition_revisions'].split('|'))
        receipts[k]=dict(scope=k,reviewer='Independent reconstruction',work_ref=work,digest=v['review_sha256'],decision='block' if v['candidate_result']=='unresolved' else 'accept')
    def event(k,action):
        row=cases[k];receipt=receipts[k];independent=action in ('accept','block')
        number=len(events)+1
        events.append(dict(sequence=number,event_id='TEST-%03d'%number,task='TEST-'+row['programme_id'],event=action,actor=receipt['reviewer'] if independent else 'Test curator',when=DATE,ref=k if independent else receipt['work_ref'] if action=='submit' else '',digest=receipt['digest'] if action!='claim' else '',note=row['candidate_answer'] if independent else row['question'],blocker=row['limits'] if action=='block' else '',next_action=follow.get(k,'') if action=='block' else ''))
    follow={'B08-03':'Obtain the applicable official checklist and review project documentation.','B32-06':'Find applicable validity guidance that reconciles the listed legacy option.','N41-01':'Confirm the applicable EU or EEA category in dated instructions.','N44-02':'Find the 2027 registration instruction and rule on concurrent remediation.','B45-01':'Resolve the published former-student scope against the direct list.'}
    def complete(k):event(k,'claim');event(k,'submit');event(k,receipts[k]['decision'])
    for k in pick[:6]:complete(k)
    event(pick[6],'claim');event(pick[6],'submit');event(pick[7],'claim')
    for f,data in [('test_queue.csv',queue),('test_receipts.csv',list(receipts.values())),('checkpoint_events.csv',events)]:
        csvwrite(OP/f,data)
    def reload(stem):
        return replay(csvread(OP/'test_queue.csv'),csvread(OP/stem),{r['scope']:r for r in csvread(OP/'test_receipts.csv')})
    before=reload('checkpoint_events.csv');csvwrite(OP/'checkpoint.csv',before)
    need(collections.Counter(r['status'] for r in before)=={'accepted':4,'blocked':2,'review':1,'working':1,'queued':3},'bad checkpoint')
    # Resume only actionable tasks from the durable state.
    for r in before:
        k=r['scope']
        if r['status']=='review':event(k,receipts[k]['decision'])
        if r['status']=='working':event(k,'submit');event(k,receipts[k]['decision'])
        if r['status']=='queued':complete(k)
    csvwrite(OP/'resumed_events.csv',events)
    final=reload('resumed_events.csv');csvwrite(OP/'resumed.csv',final)
    need(final==reload('resumed_events.csv'),'non-deterministic replay')
    need(sum(x['status']=='accepted' for x in final)==6 and sum(x['status']=='blocked' for x in final)==5,'wrong results')
    need(before[:6]==final[:6] and len(events)==33,'work repeated')
    problems=[]
    def reject(name,call):
        try:call()
        except ValueError as ex:problems.append(dict(defect=name,result='rejected',diagnostic=str(ex)))
        else:raise AssertionError(name)
    reject('duplicate target under new task',lambda:replay(queue+[dict(queue[0],task='another')],events,receipts))
    reject('second claim',lambda:replay(queue,events+[dict(events[0],sequence=34,event_id='extra',actor='Other')],receipts))
    reject('simultaneous claim',lambda:replay(queue,events[:1]+[dict(events[0],sequence=2,event_id='extra',actor='Other')],receipts))
    reject('out of order',lambda:replay(queue,events[1:],receipts))
    reject('no receipt',lambda:replay(queue,events,{}))
    for name,i,kw in [('self approval',2,dict(actor='Test curator')),('stale version',2,dict(digest='old')),('missing blocker',8,dict(blocker='')),('false acceptance',8,dict(event='accept')),('wrong receipt',2,dict(ref=pick[1]))]:
        x=copy.deepcopy(events);x[i].update(kw);reject(name,lambda:replay(queue,x,receipts))
    # Exercise a separate production coverage guard with fixture tokens only.
    sheet=[dict(scope='fixture',topic=t,disposition='captured',condition_refs='fixture condition',evidence_id='sample',reason='fixture only',collector='A',reviewer='B',review='checked',review_ref='R',blocker='',next_action='') for t in TOPICS]
    verify=lambda d:coverage(['fixture'],d,{'sample'})
    need(verify(sheet)=='documented','coverage fixture')
    reject('missing topic',lambda:verify(sheet[:-1]))
    reject('duplicate topic',lambda:verify(sheet+sheet[:1]))
    for name,kw in [('unknown citation',dict(evidence_id='fake')),('missing independent check',dict(reviewer='A')),('open item without follow-up',dict(disposition='open'))]:
        reject(name,lambda:verify([dict(sheet[0],**kw)]+sheet[1:]))
    need(verify([dict(sheet[0],disposition='open',blocker='missing link',next_action='check later')]+sheet[1:])=='open','open point cannot be closed')
    csvwrite(OP/'batch_failures.csv',problems)
    with (OP/'coverage_template.csv').open('w',newline='') as f:csv.writer(f).writerow(list(sheet[0]))
    with (OP/'events_template.csv').open('w',newline='') as f:csv.writer(f).writerow(list(events[0]))
    print('Restart PASS. Before: 4 accepted, 2 blocked, 1 awaiting review, 1 working, 3 queued. After: 6 accepted fragments, 5 blocked. No repeated claims, 33 events.',len(problems),'negative controls.')
if __name__=='__main__':run()
