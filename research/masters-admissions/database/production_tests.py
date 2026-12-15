"""Both rosters, independent review, sequence and stop checks in temporary directories."""
from copy import deepcopy
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
from calibration.tests import run as synthetic
from comparison_tests import fixture, reject
import production_run as a

def sample(batch):
    result=[]
    synthetic(a.ROOT/batch,a.p.TOPICS,fixture,a.p.UNI,result.append)
    data=result[0]
    for r in data['routes']:
        r['university']=a.UNIVERSITY[batch]
    for r in data['rules']+data['issues']:
        r['level']='B'
    for m in data['metrics']:
        m['agents']='6'
    return data

def write(folder,data,review):
    d=deepcopy(data)
    if not review:
        d['reviews']=[]
        d['metrics']=[x for x in d['metrics'] if x['session']=='collect']
        for w in d['work']:
            w['status']='submitted'
    checks=[]
    for w in d['work']:
        prefix='R' if review else 'C'
        checks.append(dict(zip(a.CHECKS,[w['programme_id'],prefix+'F','faculty',prefix+'P','pathway',
                           prefix+'X','counterexample','verified','E'])))
    for k,rows in dict(d,checks=checks,findings=[]).items():
        fields=a.CHECKS if k=='checks' else a.FIND if k=='findings' else a.c.FIELDS[k]+a.EXTRA.get(k,[])
        with (folder/(k+'.csv')).open('w',newline='') as f:
            writer=a.csv.DictWriter(f,fields,lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)

def run(rosters,tables):
    # The real historical replay has already passed. Use only its schema in this isolated state machine.
    def archive(*args):
        t={k:[rows[0].copy()] for k,rows in tables.items() if k!='consequences'}
        for key in ('rules','issues'):
            t[key].extend(r.copy() for r in tables[key] if r[key[:-1]+'_id'].startswith('N002.'))
        t['register']=[dict(x,status='reserved') for x in tables['register'] if x['batch'] in a.BATCHES]
        return t,{},dict(data_sha256='fixture')
    examples={b:sample(b) for b in a.BATCHES}
    real=a.ROOT
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
        root=Path(tmp)
        for b in a.BATCHES:
            folder=root/b/'collection'
            folder.mkdir(parents=True)
            (root/b/'plan.csv').write_bytes((real/b/'plan.csv').read_bytes())
            for name in a.old.FILES|{'checks.csv','findings.csv'}:
                header=(real/b/'collection'/name).read_text().splitlines()[0]+'\n'
                (folder/name).write_text('{}\n' if name=='logic.json' else header)
        (root/'N002/final').mkdir(parents=True)
        a.shutil.copyfile(real/'N002/final/comparison.csv',root/'N002/final/comparison.csv')
        a.shutil.copyfile(real/'N002-levels.csv',root/'N002-levels.csv')
        m=SimpleNamespace(H=root/'handover.json',cat=SimpleNamespace(Baseline=lambda:None))
        def call(*args):
            with patch.object(sys,'argv',['manage.py',*args]):
                a.main(m)
        def seal(state):
            call('--seal',state,'--reason','fixture')
            call()
        def sign():
            sig=a.load(folder,b,rosters[b],'pause',preview=True)[4]
            for r in d['reviews']:
                r['fingerprint']=sig[r['programme_id']]
            write(folder,d,True)
        with patch.object(a,'ROOT',root),patch.object(a.old,'main',archive),patch.object(a.old,'plans',lambda _:rosters):
            m.H.write_text(json.dumps(dict(stage=a.STAGES[0],snapshots={b+'/collection':a.p.digest(root/b/'collection') for b in a.BATCHES})))
            reject(seal,'N003_reviewed')
            for b,d in examples.items():
                folder=root/b/'collection'
                write(folder,d,False)
                reject(seal,'N003_reviewed' if b=='N003' else 'production_stop')
                seal('pause')
                seal(b+'_collected')
                call('--begin','review')
                folder=root/b/'review'
                write(folder,d,True)
                sign()
                stop='N003_reviewed' if b=='N003' else 'production_stop'
                checks=folder/'checks.csv'
                original=checks.read_text()
                for x,y in [('verified','incomplete'),('RF','CF'),('RP','RX')]:
                    checks.write_text(original.replace(x,y))
                    reject(seal,stop)
                checks.write_text(original)
                d['issues'][0]['level']='D'
                write(folder,d,True)
                reject(seal,stop)
                d['issues'][0]['level']='A'
                write(folder,d,True)
                reject(seal,stop)  # stale signature
                sign()
                reject(seal,stop)  # signed but unreported reclassification
                for v in d['reviews']:
                    v['corrections']='academic=1 evidence=0 scope=0 shared issue reclassified'
                sign()
                with (folder/'findings.csv').open('a',newline='') as f:
                    a.csv.writer(f,lineterminator='\n').writerow(['delta','|'.join(rosters[b]),'interpretation',
                        'prior assessment','curriculum impact','E','check course choice','A','RX'])
                seal(stop)
                source=root/b/'collection'/'rules.csv'
                saved=source.read_bytes()
                source.write_bytes(saved+b'\n')
                reject(call)
                source.write_bytes(saved)
            reject(seal,'production_stop')
            a.check(json.loads(m.H.read_text())['next_dispatch'] is None,'unbounded continuation')
    print('N003 and N004 synthetic submissions, reviews, interruptions and negative checks passed.')
