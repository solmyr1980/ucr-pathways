"""Read-only acceptance check for the next authorised repair. No dispatch."""
import csv
import sys
from pathlib import Path
from repair import require
from screening import TESTS

HOST = 'nomination language prior_study load course_access recognition return_progression'.split()
KEY = 'scope provider direction cohort'.split()
FIELDS = KEY + 'test outcome evidence_ids rule_id issue_id reason investigator'.split()

def read(folder,name):
    with (folder/(name+'.csv')).open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))

def verify(inventory, decisions, scopes, evidence, applications, issues):
    paths = set()
    for r in inventory:
        key = tuple(r[k] for k in KEY)
        require(all(v.strip() for v in key) and key not in paths and key[0] in scopes,'Invalid inventory')
        require(r['inventory_evidence'].strip(),'Empty inventory citation')
        require(key[2] in {'local','incoming','outgoing','feeder','joint','visiting'},'Unknown direction')
        require(r['inventory_evidence'] in evidence,'Missing inventory evidence')
        paths.add(key)
    require(paths and {k[0] for k in paths if k[2]=='local'}==scopes,'Missing scope from inventory')
    required = {(k,test) for k in paths for test in (list(TESTS) if k[2]=='local' else HOST)}
    people = set()
    for r in decisions:
        key = tuple(r[k] for k in KEY)
        item = key,r['test']
        require(item in required,'Unexpected or duplicated decision')
        required.remove(item)
        refs = set(r['evidence_ids'].split('|'))
        require('' not in refs and refs <= evidence and r['reason'].strip() and r['investigator'].strip(),'Missing support')
        people.add(r['investigator'])
        pair = key[0],r['rule_id']
        if r['outcome']=='held':
            require((*pair,r['issue_id']) in issues and pair in applications and refs & applications[pair],'Unbound hold')
        elif r['outcome']=='verified':
            require(pair in applications and refs & applications[pair] and not r['issue_id'],'Unbound decision')
        else:
            require(r['outcome']=='inapplicable' and not r['rule_id'] and not r['issue_id'],'Unresolved coverage')
    require(not required,'Missing provider decisions '+str(sorted(required)[:2]))
    return paths,people

def run(folder):
    results = []
    for role in ('collection','review'):
        d = folder/role
        scopes = {r['scope'] for r in read(d,'routes')}
        evidence = {r['evidence_id'] for r in read(d,'evidence') if r['url'] and r['locator'] and r['checked_on']}
        rules = {r['rule_id'] for r in read(d,'rules')}
        apps = {(s,r['rule_id']):set(r['evidence_ids'].split('|')) for r in read(d,'applications')
                for s in r['scopes'].split('|') if r['rule_id'] in rules}
        holds = {(s,k,r['issue_id']) for r in read(d,'issues') for s in r['scopes'].split('|')
                 for k in r['rule_ids'].split('|') if r['trigger'] and r['consequence']}
        decisions = read(d,'decisions')
        require(decisions and list(decisions[0])==FIELDS,'Unexpected decision columns')
        results.append(verify(read(d,'providers'),decisions,scopes,evidence,apps,holds))
    (before,c),(after,r) = results
    require(before <= after and not c&r,'Lost pathway or overlapping investigators')
    print('Structural coverage passes. Independent academic sign-off still required.')

def tests():
    def case(direction):
        row = dict(zip(KEY,['s','provider',direction,'2027']))
        inv = [dict(row,inventory_evidence='e')]
        ds = [dict(row,test=test,outcome='verified',rule_id='k',issue_id='',reason='case',
                   investigator='r',evidence_ids='e') for test in (TESTS if direction=='local' else HOST)]
        if direction!='local':
            base,local,*_ = case('local')
            inv += base
            ds += local
        return inv,ds,{'s'},{'e'},{('s','k'):{'e'}},{('s','k','i')}
    def reject(*args):
        try:
            verify(*args)
        except ValueError:
            return
        raise AssertionError('Invalid coverage accepted')
    for direction in ('local','incoming','outgoing','feeder','joint','visiting'):
        inv,rows,*refs = case(direction)
        verify(inv,rows,*refs)
        for i in range(len(rows)):
            reject(inv,rows[:i]+rows[i+1:],*refs)
        for change in (dict(direction='other'),dict(cohort='2026'),dict(rule_id='other'),
                       dict(outcome='held'),dict(evidence_ids='unknown'),dict(outcome='unknown')):
            reject(inv,[dict(rows[0],**change)]+rows[1:],*refs)
        verify(inv,[dict(rows[0],outcome='held',issue_id='i')]+rows[1:],*refs)
        reject(inv+[dict(inv[0],provider='second')],rows,*refs)

if __name__=='__main__':
    run(Path(sys.argv[1]))
