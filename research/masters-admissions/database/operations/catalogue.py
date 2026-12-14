"""Read-only, two-way catalogue checks. Python 3.10+ and openpyxl.
Print the group index, coverage report or test results. Never edit the frozen register.
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import re
import sys
from urllib.parse import urlparse
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
REGISTER = HERE.parent / 'population/Admissions-Register.xlsx'
FIELDS = ('kind scan_id position expected_items registry_keys institution official_name target_id listing_id row_id '
          'other_target_id addition_id applicant_scope intake cycle source_url source_section verified_on '
          'evidence_ref disposition rule_ref exceptions rationale').split()
DECISIONS = {
    'scan': {'catalogue','detail','partial'},
    'link': {'matched','closed','outside','open'},
    'missing': {'closed','outside','open'},
    'extra': {'added','outside','open'},
    'relation': {'distinct','shared','successor','merged','open'},
}
PRIMARY = '2027-09'
APPLICANT = 'UCR-WO-LAS'

def check(ok,why):
    if not ok:
        raise ValueError(why)

def rows(sheet):
    stream=sheet.iter_rows(values_only=True)
    names=next(stream)
    return [dict(zip(names, (v if v is not None else '' for v in x))) for x in stream]

class Baseline:
    def __init__(self):
        w=load_workbook(REGISTER,read_only=True)
        self.add_fields=list(next(w['Additions'].values))
        raw,links,targets,labels=map(lambda k:rows(w[k]),('Crosswalk','Transitions','Register','Listings'))
        w.close()
        self.reg={r['target_id']:r for r in targets}
        self.cross={r['row_id']:r for r in raw}
        self.pairs={frozenset([x['from_target'],x['to_target']]) for x in links}
        self.registry={t:r['provider_id'] or r['board_id'] for t,r in self.reg.items()}
        check(len(set(self.registry.values()))==43,'Unexpected provider or missing-provider keys')
        self.groups=defaultdict(set)
        self.members=defaultdict(set)
        listings={r['listing_id']:r['target_id'] for r in labels}
        for t,r in self.reg.items():
            group=r['review_group_id']
            check(group==(r['parent_target_id'] or t) and group in self.reg,'Review group mismatch')
            self.groups[group].add(t)
        for rid,row in self.cross.items():
            check(listings[row['listing_id']]==row['target_id'],'Listing owner mismatch')
            self.members[row['target_id']].add(rid)
        check((len(self.groups),len(self.reg),len(listings),len(self.cross),len(self.pairs))==
              (831,1549,1686,1873,37),'Unexpected baseline')
        check(set(self.members)==set(self.reg) and {r['listing_id'] for r in raw}==set(listings),'Incomplete baseline')

    def index(self,out):
        dest=csv.writer(out,lineterminator='\n')
        dest.writerow(['review_group_id','board_id','registry_keys','provider','programme_or_unlinked_variant','targets',
                       'listings','source_rows','rows_with_date_alerts','candidate_pairs','target_ids'])
        for group,targets in sorted(self.groups.items()):
            r=self.reg[group]
            raw=[self.cross[i] for t in targets for i in self.members[t]]
            dest.writerow([group,r['board_id'],' '.join(sorted({self.registry[t] for t in targets})),r['provider'],r['programme'] or r['track'],len(targets),
                           len({x['listing_id'] for x in raw}),len(raw),sum(bool(x['date_alerts']) for x in raw),
                           sum(bool(p & targets) for p in self.pairs),', '.join(sorted(targets))])

def read(path,fields):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        check(reader.fieldnames==list(fields), 'Wrong headers in '+path.name)
        data=list(reader)
    check(all(None not in row and None not in row.values() for row in data),'Malformed CSV row')
    return data

def required(row,fields):
    for k in fields.split():
        check(row[k].strip(), 'Missing '+k)

def evidence(row):
    required(row,'source_url source_section verified_on rationale institution intake applicant_scope')
    url=urlparse(row['source_url'])
    check(url.scheme in ('http','https') and url.hostname,'Source URL')
    check(date.fromisoformat(row['verified_on']).isoformat()==row['verified_on'],'Check date')

def audit(base,data,additions):
    new={}
    added_targets=set()
    for x in additions:
        aid=x['addition_id']
        check(re.fullmatch('A-[a-f0-9]{32}',aid) and aid not in new,'Addition ID')
        evidence(x)
        required(x,'kind programme assigned_target_id disposition')
        target=x['assigned_target_id']
        check(target==aid or target in base.reg,'Addition destination')
        check(x['parent_target_id']!=aid,'Addition cannot parent itself')
        new[aid]=x
        if target==aid:
            added_targets.add(target)
    for aid,record in new.items():
        seen={aid}
        parent=record['parent_target_id']
        while parent and parent not in base.reg:
            check(parent in added_targets and parent not in seen,'Unknown or circular addition parent')
            seen.add(parent)
            parent=new[parent]['parent_target_id']
    scans={}
    for x in data:
        kind=x['kind']
        check(x['disposition'] in DECISIONS.get(kind,set()),'Invalid kind or disposition')
        evidence(x)
        required(x,'cycle evidence_ref')
        if kind=='scan':
            required(x,'scan_id official_name expected_items')
            check(x['scan_id'] not in scans,'Duplicate scan')
            keys=set(x['registry_keys'].split())
            check(keys<=set(base.registry.values()),'Unknown registry key')
            check(x['expected_items'].isdigit() and int(x['expected_items'])<=100000,'Entry count')
            check(not any(x[k] for k in ['target_id','listing_id','row_id','other_target_id','addition_id','position']),'Scan carries comparison IDs')
            scans[x['scan_id']]=x
    observed={}
    touched=defaultdict(set)
    outcomes=defaultdict(set)
    primary=defaultdict(set)
    duplicate=set()
    active_add=set()
    pairs={}
    shared=[]
    rules=set()
    open_items=0
    open_targets=set()
    extra_unresolved=set()
    extra_positions=defaultdict(set)
    source_actions=defaultdict(set)
    entry_actions=defaultdict(set)
    for x in data:
        k,s,p,t,rid,d=(x[h] for h in ('kind','scan_id','position','target_id','row_id','disposition'))
        if k=='scan':
            continue
        check(not x['expected_items'] and not x['registry_keys'],'Count and registry keys belong to scan')
        if d=='open':
            open_items+=1
        if k=='relation':
            other=x['other_target_id']
            pair=frozenset((t,other))
            check(len(pair)==2 and all(u in base.reg or u in added_targets for u in pair),'Invalid relation endpoints')
            check(not any((s,p,rid,x['listing_id'],x['addition_id'])),'Relation must retain separate listing links')
            identity=(pair,x['applicant_scope'],x['intake'])
            check(identity not in pairs,'Duplicate relation')
            pairs[identity]=d
            if d=='open':
                open_targets.update(pair)
            if d=='shared':
                required(x,'rule_ref exceptions')
                shared.append(x)
            continue
        check(s in scans and not x['other_target_id'],'Unknown scan or misplaced relation')
        check(x['institution']==scans[s]['institution'],'Different institution on comparison')
        if k in ('link','extra'):
            required(x,'official_name')
            check(p.isdigit() and 1<=int(p)<=int(scans[s]['expected_items']) and p==str(int(p)),'Entry position')
            entry_actions[s,p,x['applicant_scope'],x['intake']].add(k)
            title=(x['official_name'],x['institution'])
            check(observed.setdefault((s,p),title)==title,'Conflicting catalogue names')
        else:
            check(not p,'Unlisted entry cannot consume a catalogue position')
            if d!='open':
                check((x['source_url'],x['source_section'])!=(scans[s]['source_url'],scans[s]['source_section']),
                      'Silence alone cannot establish closure')
        aid=x['addition_id']
        fingerprint=(s,p,rid,x['applicant_scope'],x['intake'])
        check(fingerprint not in duplicate,'Duplicate comparison')
        duplicate.add(fingerprint)
        if k=='extra':
            extra_positions[d].add((s,p))
            check(not (rid or t or x['listing_id']),'Addition cannot replace a baseline reference')
            if d=='open':
                extra_unresolved.add(s)
            if d=='added':
                check(aid in new,'Addition missing from Additions')
                check(all(x[field]==new[aid][field] for field in ('institution','intake','applicant_scope')),'Addition scope')
                active_add.add(aid)
                t=new[aid]['assigned_target_id']
            else:
                check(not aid,'Only an added item uses addition_id')
        else:
            check(not aid and rid in base.cross and base.cross[rid]['target_id']==t and
                  base.cross[rid]['listing_id']==x['listing_id'],'Broken target, listing or source row')
            check(base.registry[t] in scans[s]['registry_keys'].split(),'Target outside declared catalogue scope')
            outcomes[rid].add(d)
            source_actions[s,rid,x['applicant_scope'],x['intake']].add(k)
            if x['intake']==PRIMARY and x['applicant_scope']==APPLICANT:
                primary[rid].add(s)
            if d=='open':
                open_targets.add(t)
        if d in ('matched','added'):
            required(x,'exceptions')
            if x['rule_ref']:
                rules.add((t,x['applicant_scope'],x['intake'],x['rule_ref']))
        if t:
            touched[s].add(t)
    check(all(len(x)==1 for x in source_actions.values()), 'Linked row also marked missing')
    check(all(len(x)==1 for x in entry_actions.values()), 'Entry linked and logged as extra')
    check(active_add==set(new),'Addition without catalogue entry')
    for x in shared:
        check(all((t,x['applicant_scope'],x['intake'],x['rule_ref']) in rules
                  for t in [x['target_id'],x['other_target_id']]),'Shared rule lacking both applicability checks')
    slots={(s,str(pos)) for s,item in scans.items() for pos in range(1,int(item['expected_items'])+1)}
    absent=slots-set(observed)
    deficient={s for s,p in absent} | {s for s,src in scans.items() if src['disposition']=='partial'}
    for s in deficient | extra_unresolved:
        open_targets.update(touched[s])
    unchecked={rid for rid in base.cross if not any(scans[s]['disposition']=='catalogue' for s in primary[rid])}
    open_targets.update(base.cross[rid]['target_id'] for rid in unchecked)
    pending=base.pairs-{pair for (pair,scope,intake),d in pairs.items() if intake==PRIMARY and scope==APPLICANT and d!='open'}
    for pair in pending:
        open_targets.update(pair)
    groups=sorted(g for g,m in base.groups.items() if m & open_targets)
    return {
        'groups_waiting':len(groups),'groups_reconciled':831-len(groups),
        'targets_waiting':len(open_targets & set(base.reg)),'baseline_rows_without_primary_catalogue_comparison':len(unchecked),
        'baseline_rows_compared':len(outcomes),'candidate_pairs_waiting':len(pending),
        'registry_keys_with_primary_comparisons':len({base.registry[base.cross[i]['target_id']] for i in set(base.cross)-unchecked}),
        'scans':len(scans),'incomplete_scans':len(deficient),'expected_items':len(slots),
        'items_without_disposition':len(absent),'open_comparisons':open_items,
        'catalogue_only_positions_added':len(extra_positions['added']),
        'catalogue_only_positions_outside_scope':len(extra_positions['outside']),
        'catalogue_only_positions_open':len(extra_positions['open']),
        'addition_records':len(new),'additional_targets':len(added_targets),
        'complete':not (groups or deficient or open_items),'waiting_group_ids':groups,
        'missing_positions':sorted(absent)
    }

def exercise(base):
    """Use only fabricated evidence in memory. Change one aspect, test, restore."""
    from copy import deepcopy
    common=dict(institution='Fixture',applicant_scope=APPLICANT,intake=PRIMARY,cycle='unstated',
                source_url='https://catalogue.example.invalid/mock',source_section='Mock',
                verified_on='2026-12-14',evidence_ref='Synthetic only',rationale='Fixture')
    def item(**values):
        return dict.fromkeys(FIELDS,'') | common | values
    data=[item(kind='scan',scan_id='S1',official_name='Synthetic index',
               expected_items=str(len(base.cross)),registry_keys=' '.join(sorted(set(base.registry.values()))),disposition='catalogue')]
    for j,(rid,row) in enumerate(base.cross.items(),1):
        data.append(item(kind='link',scan_id='S1',position=str(j),official_name='Synthetic '+str(j),
                         target_id=row['target_id'],listing_id=row['listing_id'],row_id=rid,
                         disposition='matched',exceptions='No exception stated in fixture'))
    for t,other in sorted(tuple(sorted(pair)) for pair in base.pairs):
        data.append(item(kind='relation',target_id=t,other_target_id=other,disposition='distinct'))
    seed=deepcopy(data)
    initial=audit(base,[],[])
    check(not initial['complete'] and initial['groups_waiting']==831,'Blank status')
    check(audit(base,seed,[])['complete'],'Complete mock coverage')
    results=['The empty template leaves 831 groups waiting and reports zero comparisons.',
             'The synthetic register covers all source records, catalogue positions and 37 candidate pairs.']
    def invalid(change,label,reason):
        sample=deepcopy(seed)
        change(sample)
        try:
            audit(base,sample,[])
        except ValueError as exc:
            check(str(exc)==reason,'Unexpected failure '+str(exc))
            results.append(label+' failed validation.')
        else:
            raise ValueError('Invalid input accepted: '+label)
    invalid(lambda a:a.append(a[1]),'A duplicate source and entry comparison','Duplicate comparison')
    invalid(lambda a:a[1].update(target_id='invalid'),'A misassigned target','Broken target, listing or source row')
    invalid(lambda a:a[0].update(registry_keys=''), 'An undeclared provider or board anchor','Target outside declared catalogue scope')
    invalid(lambda a:a[1].update(source_section=''),'A missing source section','Missing source_section')
    invalid(lambda a:a[1].update(kind='missing',position='',disposition='closed'),
            'Claiming closure solely from absence','Silence alone cannot establish closure')
    invalid(lambda a:a[-1].update(disposition='shared',rule_ref='v1',exceptions='Fixture'),
            'Sharing without both applicability records','Shared rule lacking both applicability checks')
    invalid(lambda a:a[1].update(kind='extra',disposition='added',row_id='',listing_id='',target_id=''),
            'A new offering with no addition record','Addition missing from Additions')
    for change,label in [
        (lambda a:a.pop(1),'An omitted source row'),
        (lambda a:a[0].update(expected_items=str(len(base.cross)+1)),'A catalogue entry without a disposition'),
        (lambda a:a.pop(),'An unanswered transition'),
        (lambda a:a[1].update(intake='2028-09'),'Only a later intake on one row'),
        (lambda a:a[1].update(applicant_scope='HBO'),'Only a different applicant category on one row'),
        (lambda a:a[0].update(disposition='partial'),'An unfinished catalogue scan'),
        (lambda a:a[1].update(disposition='open'),'A comparison left open')]:
        sample=deepcopy(seed)
        change(sample)
        check(not audit(base,sample,[])['complete'],label+' passed')
        results.append(label+' blocked completion.')
    data[-1].update(disposition='shared',rule_ref='v1',exceptions='Local terms retained separately')
    endpoints={data[-1]['target_id'],data[-1]['other_target_id']}
    for row in data:
        if row['target_id'] in endpoints and row['kind']=='link':
            row['rule_ref']='v1'
    aid='A-00000000000040008000000000000000'
    add=dict.fromkeys(base.add_fields,'') | common | dict(addition_id=aid,assigned_target_id=aid,programme='Fixture',
                                                         kind='programme',disposition='queued')
    data[0].update(expected_items=str(len(base.cross)+1))
    data.append(item(kind='extra',scan_id='S1',position=data[0]['expected_items'],official_name='Fixture',
                     addition_id=aid,disposition='added',exceptions='No exception stated in fixture'))
    expanded=audit(base,data,[add])
    check(expanded['complete'] and expanded['baseline_rows_compared']==1873 and expanded['additional_targets']==1
          and expanded['catalogue_only_positions_added']==1,
          'New target changed baseline or shared-rule error')
    results.append('Two scoped links support one shared rule. A new target leaves the baseline at 1,873 rows.')
    check(audit(base,seed,[])['complete'] and audit(base,[],[])==initial,'Fixture restoration')
    results.append('Restoring the original fixture and empty queue reproduced both results.')
    print('# Catalogue check results\n')
    print('14 December 2026 · Phase 1\n')
    print('All checks passed in memory. The synthetic catalogue spans every register key to test the full counts. No official catalogue was collected.\n')
    print('\n'.join('- '+x for x in results))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file',type=Path,default=HERE/'catalogue.csv')
    parser.add_argument('--additions',type=Path,default=HERE/'additions.csv')
    parser.add_argument('--require-complete',action='store_true')
    parser.add_argument('--details',action='store_true')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--index',action='store_true')
    mode.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    base=Baseline()
    if args.index:
        base.index(sys.stdout)
    elif args.self_test:
        exercise(base)
    else:
        status=audit(base,read(args.file,FIELDS),read(args.additions,base.add_fields))
        for k,v in status.items():
            if not isinstance(v,list) or args.details:
                print(k,'=',v)
        if args.require_complete and not status['complete']:
            raise SystemExit('Catalogue reconciliation remains incomplete.')

if __name__=='__main__':
    main()
