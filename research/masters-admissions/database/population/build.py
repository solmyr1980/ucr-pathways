"""Reproduce the frozen WO-MA crosswalk. No network calls, admissions decisions or live-state edits."""
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import argparse, csv, hashlib, json, os, re, shutil, subprocess, tempfile
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
DUO = 'WO-MA-2026-08-21.csv'
FINGERPRINTS = {
 DUO: '6ffcd993cd9a18ec22b098013eda78b9790aadeb208b722d0268e45036af8cf1',
 'batch-02-2027-09.md': '16450a192327a01ea9566d94656df0f2bddecbda2ccb2aa8a03cbb71a5ae9f22',
 'programmes.csv': '6c06ec26c0a4f140a99ad8cd24d3e62cf487ee41257dae7312fe8bc56943101a',
 'master_admission_requirements.xlsx': '8a67d3716fd1b0dd623883eb580fd56e8e533891ae4beab26bff6a3b697f5262',
}
FREEZE = '2026-08-21'
ENTRY = '2027-09-01'
P = 'OPLEIDING'
V = 'VARIANT'
U,B,A = 'OPLEIDINGSEENHEIDCODE','ONDERWIJSBESTUURID','ONDERWIJSAANBIEDERID'
C,F,T = 'ERKENDEOPLEIDINGSCODE','VARIANT_VAN','SOORT'
OWN,NAME,EN = 'EIGENNAAM','NAAM_LANG','EIGENNAAM_ENGELS'
MODE,LANG,LOC = 'VORM','VOERTAAL','ONDERWIJSLOCATIECODE'
OFFER = 'AANGEBODEN_OPLEIDINGCODE'
BEG,END = 'BEGINDATUM','EINDDATUM'
FROM,UNTIL = 'AANGEBODEN_OPLEIDING_BEGINDATUM','AANGEBODEN_OPLEIDING_EINDDATUM'
FIRST,LAST = 'EERSTE_INSTROOMDATUM','LAATSTE_INSTROOMDATUM'
BOARDS = {
 'University of Groningen':'107B448', 'Utrecht University':'107B449',
 'Wageningen University':'107B451', 'Maastricht University':'107B471',
 'University of Amsterdam':'107B473', 'Tilburg University':'107B481',
 'Vrije Universiteit Amsterdam':'107B482', 'Radboud University':'107B484',
 'University of Twente':'107B523', 'Erasmus University Rotterdam':'107B576',
 'Leiden University':'107B578', 'Delft University of Technology':'107B605',
}
# Pilot 01–40 use their published unit. These five programme anchors were checked by
# university, programme name (including the international label), EC when specified, and code.
NEW = {41:'1001O6343',42:'1001O7372',43:'1015O6651',44:'1016O8552',45:'1001O7467'}
# Each note records the identity check still needed. No route is inferred from a title.
PILOT_CHECKS = {
 1:'Check which of the two locations offers International Politics and whether entry differs.',
 2:'Keep the Konstanz first year separate. RIO lists the Utrecht 60 EC component of a 120 EC double degree.',
 3:'Keep the registered variant separate from the broader parent.',
 4:'Check both Sociology variants. Neither registry name identifies this specialisation.',
 5:'Find the Social and Organisational Psychology track within Psychology.',
 6:'Reconcile the research theme and Social Psychology pathway with the parent.',
 7:'Confirm the selected track and its subject combinations within the research degree.',
 8:'One named listing matches the pilot. Do not apply it to all eight labels.',
 9:'Confirm that the common entry rules cover all selected tracks.',
 10:'Locate Policy Economics and its degree-specific admission matrix.',
 11:'Locate Leadership and Change Management within the broader registration.',
 12:'Check first-choice ranking and the Strategy track.',
 13:'Check whether the programme still has a single route without tracks.',
 14:'Check the Governance orientation separately.',
 15:'Distinguish the non-teaching route from teacher training.',
 16:'The English open curriculum label identifies the vrije opleiding listing. Confirm its separate route.',
 17:'Find Earth System Governance inside the registered Sustainable Development variant.',
 18:'The selected track also has its own registered variant. Keep the historical Biology anchor.',
 19:'Verify common entry across specialisations.',
 20:'Check the Research specialisation separately from broader entry.',
 21:'Keep Applied Musicology as the selected variant.',
 22:'Check New Media and Digital Culture within the 60 EC degree. Keep the 90 EC registration separate.',
 23:'Check the 60087 to 60864 transition for Art History. Both mode labels at 60087 need reconciliation.',
 24:'Retain the research variant and verify its current title.',
 25:'Check programme-level entry and any track exceptions.',
 26:'Verify the historical common-entry claim across the general and three named listings.',
 27:'Check the historical variant and its current offering.',
 28:'Preserve this variant and the named UCR and general routes independently.',
 29:'The provider is missing. Locate Human Factors & Cognition under Twente Psychology.',
 30:'Two labels share one offer ID. Verify the name change and dates before linking versions.',
 31:'Confirm whether Marketing Management publishes additional specialisations.',
 32:'Two source rows name the selected specialisation. Check full-time and part-time entry independently.',
 33:'Keep this variant distinct from the parent and sibling business degrees.',
 34:'Check both modes and the launch of the September 2026 registration.',
 35:'Compare the degree variant separately from the exchange and bijvakstudent entries.',
 36:'Verify whether common admission covers all AI specialisations.',
 37:'Verify whether common admission covers all climate tracks.',
 38:'Keep Marine Sciences separate from sibling variants.',
 39:'The own name identifies Sustainable Citizenship under the registered Dutch title.',
 40:'Retain the Utrecht variant. Avoid confusion with the similarly named Amsterdam track.',
 41:'The registered name spells out and. Verify current entry and any tracks.',
 42:'The own name matches the selected track. Confirm both full-time and part-time routes.',
 43:'Verify the Mathematics variant and track scope.',
 44:'The new 60866 registration is 60 EC. Confirm continuity from 60822 and locate the selected track.',
 45:'The RIO title is broader than the selected track. Check both modes and the actual start month.',
}
CHILD_LINKS = {
 4:[('1015O5927','sibling_to_check'),('1015O5928','sibling_to_check')],
 18:[('1015O6503','named_variant')],
 35:[('1015O7316','degree_candidate'),('1015O7317','scope_check'),('1015O7318','scope_check')],

}
NAMED = {16:'Mathematics - vrije opleiding',8:'Master Psychology Specialisation Work & Organisational Psychology',
         30:'Methodology, Statistics and Data Science',
         32:'Master International Business specialisation Strategy and Innovation',
         39:'Cultural Anthropology: Sustainable Citizenship',42:'Urban and Economic Geography'}
# Unverified links. These supplement the mechanical same-date, same-load title comparison.
RELATED = [
 ('1001O6914','1016O5053','Financial Management title change at the same board, date and study load'),
 ('1001O7209','1016O2768','Overlapping Utrecht registrations with the same title and different loads'),
 ('1001O7239','1001O8940','Overlapping Utrecht registrations with the same title and different loads'),
 ('1016O4282','1001O7239','Unlinked variant with the same title as an ending Utrecht registration'),
 ('1016O4282','1001O8940','Unlinked variant with the same title as a newer Utrecht registration'),
 ('1001O7621','1016O6516','Science Education title overlap at the same board, date and load'),
 ('1001O6649','1001O8804','Possible consolidation into Computer and Embedded-Systems Engineering'),
 ('1001O6676','1001O8804','Possible consolidation into Computer and Embedded-Systems Engineering'),
 ('1016O1876','1016O2015','Same board and joint title, one missing recognised code'),
 ('1015O8101','1001O8871','Joint title across two boards, one missing recognised code'),
 ('1016O0267','1001O7169','Joint title across two boards, one missing recognised code'),
 ('1016O3166','1016O2226','Crop Biotechnology titles at Maastricht, one missing recognised code'),
 ('1015O8102','1001O6250','European Studies titles at Maastricht, one missing recognised code'),
 ('1015O8082','1001O6252','Mental Health titles at Maastricht, one missing recognised code'),
 ('1015O8081','1001O7079','Media Culture titles at Maastricht, one missing recognised code'),
]
def require(test,desc):
    if not test: raise ValueError(desc)

def as_table(items):
    keys=list(items[0])
    require(all(list(row)==keys for row in items),'Unequal columns')
    return [keys]+[list(row.values()) for row in items]

def unique(items):
    return ', '.join(dict.fromkeys(x for x in items if x))

def distinct(records,key):
    return unique(r[key] for r in records)

def target(r):
    return ('P-' if r[T]==P else 'V-')+r[U]+'-'+(r[A] or 'UNK')

def listing(r):
    return 'L-'+hashlib.sha256((target(r)+'\0'+r[OWN]).encode()).hexdigest()[:14]

def field(r):
    return r[C] if r[T]==P else r[F]

def labels(r):
    return {re.sub(r'[^a-z0-9]+','',x.lower().replace('&',' and ')) for x in (r[NAME],r['INTERNATIONALE_NAAM']) if x}

def row_id(i):
    return f'R20260821-{i:04d}'

def load_inputs(base):
    repo=base.parent
    paths=[base/'population'/DUO, repo/'programmes.csv',base/'master_admission_requirements.xlsx',
           base/'evidence'/'batch-02-2027-09.md']
    for path in paths:
        require(hashlib.sha256(path.read_bytes()).hexdigest()==FINGERPRINTS[path.name],
                f'Version mismatch in {path.name}. Preserve this release. Review new sources separately.')
    source,programmes,production,evidence=paths
    note=evidence.read_text(encoding='utf-8')
    records={}; lines={}
    counts=Counter({'HBO-BA': 2523, 'HBO-MA': 684, 'HBO-AD': 565, 'HBO-PM': 73, 'WO-MA': 1873, 'HBO-O': 8, 'WO-BA': 1051, 'WO-PM': 142})  # Full DUO release control totals, before projection
    with source.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            num=int(row.pop('record'))
            lines[num]=(int(row.pop('first')),int(row.pop('last')))
            require(num not in records and row['NIVEAU']=='WO-MA','Invalid source record')
            records[num]=row
    with programmes.open(encoding='utf-8-sig',newline='') as f:
        pilot={r['programme_id']:r for r in csv.DictReader(f)}
    wb=load_workbook(production,read_only=True)
    prod={}; frequency=Counter()
    for x in list(wb['admission_requirements'].values)[1:]:
        require(x[:5]==prod.setdefault(x[0],x[:5]),'Conflicting production fields')
        frequency[x[0]]+=1
    wb.close()
    for n,u in NEW.items():
        mid=f'MA-{n:02d}'
        match,=[x for x in note.splitlines() if x.startswith(f'| {mid} |')]
        require(match.split('|')[2].strip().startswith(u+',') and prod[mid][3] in match.split('|')[2],mid+' dated evidence link')
    require(len(records)==counts['WO-MA']==1873,'Source controls')
    require((len(pilot),len(prod),sum(frequency.values()),len(pilot.keys()&prod.keys()))==(40,11,298,6),'Pilot controls')
    return records,lines,counts,pilot,prod,frequency

def checks(r,parent):
    # DUO period ends are exclusive. The last intake itself is included.
    bounds=[]; detail=[]
    for fieldname in (BEG,END,FROM,UNTIL,FIRST,LAST):
        if r[fieldname]: date.fromisoformat(r[fieldname])
    for start,end in ((BEG,END),(FROM,UNTIL),(FIRST,LAST)):
        if r[start] and r[end]:
            require(r[start]<=r[end] if start==FIRST else r[start]<r[end],'Invalid bounds')
    for s,k in ((BEG,'registration'),(FROM,'offering'),(FIRST,'first_entry')):
        if r[s]>ENTRY: bounds.append(k+'_later')
        if r[s]>FREEZE: detail.append(k+'_after_freeze')
    for s,k in ((END,'registration'),(UNTIL,'offering')):
        if r[s] and r[s]<=ENTRY: bounds.append(k+'_ended')
    if r[LAST] and r[LAST]<ENTRY: bounds.append('last_entry_earlier')
    if r[LAST]==ENTRY: detail.append('last_entry_on_reference_date')
    if parent:
        if parent[END] and parent[END]<=ENTRY: bounds.append('parent_ended')
        if parent[BEG]>ENTRY: bounds.append('parent_later')
    if not r[A]: detail.append('provider_missing')
    if not field(r): detail.append('code_missing' if r[T]==P else 'parent_code_missing')
    if not r[LANG]: detail.append('language_missing')
    if ',' in r[LANG]: detail.append('multiple_languages')
    if not r[LOC]: detail.append('location_missing')
    if not r[MODE]: detail.append('mode_missing')
    if r['EISEN_WERKZAAMHEDEN']=='EISEN': detail.append('work_signal')
    if r['STUDIEKEUZECHECK']=='STUDIEKEUZE_CHECK_VAN_TOEPASSING': detail.append('study_check_signal')
    names=' '.join(r[x] for x in (NAME,OWN,EN,'INTERNATIONALE_NAAM'))
    if re.search(r'\b(?:exchange|bijvakstudent|gaststudent)\b',names,re.I): detail.append('visiting_student_label')
    if re.search('educatieve module',names,re.I): detail.append('module_label')
    if re.search(r'\b(?:vrij|vrije)\b',names,re.I): detail.append('free_programme_label')
    if re.search('hogeschool|applied sciences',r['ONDERWIJSBESTUUR_NAAM'],re.I): detail.append('institution_scope')
    if re.search(r'\b(?:joint|jd)\b',names,re.I): detail.append('joint_title')
    if re.search(r'\b(?:double|dual degree)\b',names,re.I): detail.append('double_title')
    if (r['SAMENWERKEND_MET'] or r['BUITENLANDSEPARTNER']): detail.append('partner_listed')
    if re.search(r'\b(?:joint[- ]degree|double[- ]degree|joint[- ]master|joint[- ]programme|Erasmus Mundus)\b',
                 names,re.I) or r['partnership_hint']=='yes': detail.append('partnership_text')
    return bounds,detail

def reconcile(records,pilot,prod,frequency,groups,parents,by_unit):
    history=[]; scope=[]; anchors={}; flags=defaultdict(list)
    for num in range(1,46):
        mid=f'MA-{num:02d}'
        old=pilot.get(mid,{})
        row=prod.get(mid,('',)*5)
        university=old.get('university',row[1])
        u=old.get('rio_unit_code',NEW.get(num))
        code=old.get('rio_recognised_or_parent_code',row[3])
        require(len(by_unit[u])==1,mid+' candidate requires review')
        t=next(iter(by_unit[u])); idx=groups[t]; root=records[idx[0]]
        require(root[B]==BOARDS[university] and code==field(root),mid+' anchor mismatch')
        if old:
            require(old['rio_name']==root[NAME] and old['rio_study_load_ec']==root['STUDIELAST'],mid+' name or load')
        if mid in prod:
            require(row[1]==university and row[3]==code,mid+' production mismatch')
            if old:
                require(not row[4] or row[4]==old['selected_specialisation'],mid+' track conflict')
            if num in NEW:
                name=row[2].replace(' (60 EC)','')
                require(re.sub(r'[^a-z0-9]+','',name.lower().replace('&',' and ')) in labels(root),mid+' name mismatch')
                if '60 EC' in row[2]: require(root['STUDIELAST']=='60',mid+' EC mismatch')
        anchors[t]=mid
        selected=old.get('selected_specialisation',row[4] or '')
        history.append(dict(programme_id=mid,target_id=t,parent_target_id=parents[t],university=university,
            selected_scope=selected,scope_check=PILOT_CHECKS[num],
            pilot_unit_code=old.get('rio_unit_code',''),registry_unit_code=u,rio_code=code,
            programme_or_variant=root[NAME],source_kind=root[T],source_rows=unique(row_id(i) for i in idx),
            pilot_csv='yes' if old else 'no',production_rows=frequency[mid],production_name=row[2],
            production_track=row[4] or '',identity_basis='pilot unit, code, board, name and load' if old else 'batch-02-2027-09.md unit, institution, code and name, with stated load',
            verification_status='historical anchor only'))
        def link(ids,kind):
            require(ids and len({target(records[i]) for i in ids})==1,mid+' scope')
            key=target(records[ids[0]])
            flags[key].append(mid)
            scope.append(dict(programme_id=mid,role=kind,target_id=key,anchor_target_id=t,
                      source_rows=unique(row_id(i) for i in ids),listing_ids=unique(listing(records[i]) for i in ids),
                      registry_name=records[ids[0]][NAME],selected_label=distinct([records[i] for i in ids],OWN) if kind!='anchor' else '',
                      status='reconcile',next_action=PILOT_CHECKS[num]))
        link(idx,'anchor')
        if num in NAMED:
            link([i for i in idx if records[i][OWN]==NAMED[num]],'matching_label')
        for child,kind in CHILD_LINKS.get(num,[]):
            child_t,=by_unit[child]
            require(parents[child_t]==t,mid+' parent mismatch')
            link(groups[child_t],kind)
        if num in (23,44):
            candidate,=by_unit['1016O8587' if num==23 else '1001O7041']
            link(groups[candidate],'transition_candidate')
    require(len(anchors)==45,'Distinct historical targets')
    return history,scope,anchors,flags

def candidate_links(groups,records,by_unit):
    roots={t:records[ids[0]] for t,ids in groups.items()}
    links=[]; edges=defaultdict(list)
    def add(a,b,why):
        x,y=roots[a],roots[b]
        edges[a].append(b); edges[b].append(a)
        links.append(dict(from_target=a,to_target=b,reason=why,from_name=x[NAME],to_name=y[NAME],
           from_code=field(x),to_code=field(y),from_ec=x['STUDIELAST'],to_ec=y['STUDIELAST'],
           from_end=x[END],to_start=y[BEG],status='verify before linking',from_rows=unique(row_id(i) for i in groups[a]),to_rows=unique(row_id(i) for i in groups[b])))
    for t,x in roots.items():
        if x[T]!=P or not x[END]: continue
        for k,y in roots.items():
            if (y[T]==P and x[B]==y[B] and x[END]==y[BEG] and x['STUDIELAST']==y['STUDIELAST']
                and labels(x)&labels(y)):
                add(t,k,'Same board, study load and normalised title. Exclusive end equals new start.')
    for x,y,note in RELATED:
        a,=by_unit[x]; b,=by_unit[y]; add(a,b,note)
    for unit,targets in by_unit.items():
        if len(targets)>1:
            a,b=sorted(targets)
            add(a,b,'Two providers for one registered joint degree. Confirm both application channels.')
    return links,edges

def make(base):
    data,lines,counts,pilot,prod,freq=load_inputs(base)
    groups=defaultdict(list); by_unit=defaultdict(set); names=defaultdict(list)
    candidates=defaultdict(set); shared_titles=defaultdict(set); offer_rows=defaultdict(list); same_rows=defaultdict(list)
    for i,r in data.items():
        t=target(r)
        groups[t].append(i); by_unit[r[U]].add(t); names[listing(r)].append(i)
        if r[T]==P and r[C]: candidates[(r[B],r[C])].add(t)
        if r[OFFER]: offer_rows[r[OFFER]].append(i)
        shared_titles[(r[B],r[NAME])].add(r[U])
        same_rows[(t,r[OWN],r[EN],r[MODE],r[LANG],r[LOC])].append(i)
    require((len(groups),len(names))==(1549,1686),'Target or listing controls')
    roots={t:data[ids[0]] for t,ids in groups.items()}
    for t,ids in groups.items():
        for key in (B,A,U,T,C,F,NAME,'STUDIELAST','ONDERWIJSAANBIEDER_NAAM'):
            require(len({data[i][key] for i in ids})==1,f'Inconsistent {key} at {t}')
    parents={}; children=defaultdict(list)
    for t,r in roots.items():
        parents[t]=''
        if r[T]==V and r[F]:
            matches=candidates[(r[B],r[F])]
            require(len(matches)==1,'Ambiguous same-board parent '+t)
            par,=matches
            require(roots[par]['STUDIELAST']==r['STUDIELAST'],'Parent EC mismatch')
            parents[t]=par
            children[par].append(t)
    pilot_links,scope_links,anchors,scope_flags=reconcile(data,pilot,prod,freq,groups,parents,by_unit)
    related,edges=candidate_links(groups,data,by_unit)
    cross=[]; register=[]; listings=[]; row_flags={}; row_dates={}
    for i,r in data.items():
        t=target(r); par=parents[t]
        dates,flags=checks(r,roots.get(par))
        same= same_rows[(t,r[OWN],r[EN],r[MODE],r[LANG],r[LOC])]
        repeated=offer_rows.get(r[OFFER],[])
        if len(repeated)>1: flags.append('repeated_offer_id')
        if len(same)>1: flags.append('similar_listing')
        row_dates[i]=dates; row_flags[i]=flags
        cross.append(dict(row_id=row_id(i),target_id=t,parent_target_id=par,listing_id=listing(r),
              source_record=i,first_line=lines[i][0],last_line=lines[i][1],rio_code=field(r),
              date_alerts=unique(dates),review_flags=unique(flags),
              same_offer_rows=unique(row_id(n) for n in repeated if n!=i),
              similar_rows=unique(row_id(n) for n in same if n!=i),disposition='pending',**r))
    def changes(rows):
        return [label for key,label in ((OWN,'name'),(EN,'English name'),(MODE,'mode'),(LANG,'language'),
                  (LOC,'location'),(FROM,'offering start'),(UNTIL,'offering end'),(FIRST,'first intake'),
                  (LAST,'last intake'),('WEBSITE','website'),('STUDIEKEUZECHECK','study choice check'),
                  ('EISEN_WERKZAAMHEDEN','work requirement'),('DEFICIENTIE','deficiency indicator'),
                  ('VERSNELD_TRAJECT','accelerated route'),('description_sha256','description')) if len({r[key] for r in rows})>1]
    def rollup(ids):
        n=sum(bool(row_dates[i]) for i in ids)
        return 'all flagged' if n==len(ids) else 'mixed' if n else 'no negative signal'
    def collect(ids,x):
        return unique(f for i in ids for f in x[i])
    for key,ids in names.items():
        rows=[data[i] for i in ids]; r=rows[0]; t=target(r)
        require(len({(target(x),x[OWN]) for x in rows})==1,'Listing ID collision')
        listings.append(dict(listing_id=key,target_id=t,registered_name=r[NAME],offering_label=r[OWN],
          english_labels=distinct(rows,EN),source_rows=unique(row_id(i) for i in ids),
          mode=distinct(rows,MODE),language=distinct(rows,LANG),location_codes=distinct(rows,LOC),
          catalogue_differences=unique(changes(rows)),date_screen=rollup(ids),review_flags=collect(ids,row_flags),
          website_hints=distinct(rows,'WEBSITE'),disposition='pending'))
    for t,ids in groups.items():
        rows=[data[i] for i in ids]; r=rows[0]; par=parents[t]
        nlabels=len({listing(x) for x in rows})
        notes=[]; flags=list(dict.fromkeys(f for i in ids for f in row_flags[i]))
        joint=any(x in flags for x in ['joint_title','double_title','partnership_text','partner_listed'])
        if t in edges: flags.append('related_target')
        if len(by_unit[r[U]])>1: flags.append('multiple_providers')
        if len(shared_titles[(r[B],r[NAME])])>1: flags.append('same_title_at_board')
        if len(ids)>1: flags.append('multiple_rows')
        if nlabels>1: flags.append('multiple_labels')
        if par and not roots[par][A]: flags.append('parent_provider_missing')
        if r[T]==P and not r[C]: notes.append('Verify recognition and programme identity.')
        if r[T]==V and not par: notes.append('Find the programme and its registered code.')
        if 'institution_scope' in flags: notes.append('Check degree issuer and WO scope.')
        if 'visiting_student_label' in flags or 'module_label' in flags:
            notes.append('Separate degree entry from visiting or module access.')
        if rollup(ids)!='no negative signal': notes.append('Check closure, replacement and other intakes.')
        if 'last_entry_on_reference_date' in flags: notes.append('Check the last stated intake.')
        if t in edges: notes.append('Resolve the candidate links in Transitions.')
        if joint: notes.append('Verify partners, application channels and shared rules.')
        if not r[A]: notes.append('Identify the provider and admissions office.')
        if nlabels>1 or len(ids)>1: notes.append('Compare all listings and delivery options.')
        if 'study choice check' in changes(rows): notes.append('Resolve the different study choice check indicators.')
        if children[t]: notes.append('Check parent rules and all registered variants.')
        if par: notes.append('Compare entry with the parent and record track exceptions.')
        if t in scope_flags: notes.append('Reconcile the historical pilot scope.')
        notes.append('Check the catalogue for missing tracks and routes.')
        basis='Separate registered variant' if r[T]==V else 'Separate registered programme'
        basis+=', same provider' if r[A] else ', provider missing'
        if len(ids)>1: basis+='. Review each source row before sharing rules'
        if r[T]==P: programme=r[NAME]; track=''
        else: programme=roots[par][NAME] if par else ''; track=r[NAME]
        register.append(dict(target_id=t,provider=r['ONDERWIJSAANBIEDER_NAAM'] or 'Unrecorded',programme=programme,track=track,
            pilot_ids=anchors.get(t,''),parent_target_id=par,rio_code=field(r),listing_count=nlabels,source_count=len(ids),
            verification_status='provisional',next_action=' '.join(notes),date_screen=rollup(ids),scope='Dutch WO LAS (UCR), September 2027 first. Check other intakes and alternatives.',
            grouping_basis=basis,work_status='queued',owner='unassigned',reviewer='unassigned',admissions_unit='unverified',
            shared_rules='unverified',source_rows=unique(row_id(i) for i in ids),related_pilot_ids=unique(scope_flags[t]),
            board_id=r[B],board_name=r['ONDERWIJSBESTUUR_NAAM'],provider_id=r[A],unit_code=r[U],kind=r[T],study_load_ec=r['STUDIELAST'],
            parent_link='not applicable' if r[T]==P else ('same board and recognised code' if par else 'unresolved'),
            registered_children=len(children[t]),candidate_links=unique(edges[t]),partner_ids=distinct(rows,'SAMENWERKEND_MET'),
            modes=distinct(rows,MODE),languages=distinct(rows,LANG),locations=distinct(rows,LOC),
            listing_differences=unique(changes(rows)),date_alerts=collect(ids,row_dates),review_flags=unique(flags),review_group_id=par or t))
    tables={'Register':as_table(register),'Crosswalk':as_table(cross),'Listings':as_table(listings),
            'Pilot links':as_table(pilot_links),'Scope links':as_table(scope_links),'Transitions':as_table(related),
            'Additions':[['addition_id','parent_target_id','institution','programme','track_or_route','kind','intake','applicant_scope','source_url','source_section','verified_on','rationale','assigned_target_id','owner','reviewer','disposition']]}
    return tables,counts

def keyed(table):
    return [dict(zip(table[0],x,strict=True)) for x in table[1:]]

def validate(tables):
    reg,cross,names,pilots,scope,related=[keyed(tables[s]) for s in ['Register','Crosswalk','Listings','Pilot links','Scope links','Transitions']]
    targets={r['target_id']:r for r in reg}; labels_index={r['listing_id']:r for r in names}
    require(len(targets)==len(reg)==1549,'Duplicate or missing target')
    require(len(cross)==len({r['row_id'] for r in cross})==1873,'Duplicate or missing source record')
    require(len(names)==len(labels_index)==1686,'Duplicate or missing listing')
    require({r['target_id'] for r in cross}==targets.keys(),'Target coverage')
    require({r['listing_id'] for r in cross}==labels_index.keys(),'Listing coverage')
    require(len({r['source_record'] for r in cross})==len(cross),'Duplicate source assignment')
    require(Counter(r[T] for r in cross)=={P:1068,V:805},'Source type counts')
    require(Counter(r['kind'] for r in reg)=={P:816,V:733},'Target type counts')
    for kind,n in ((P,810),(V,733)):
        require(len({(r[B],r[U]) for r in cross if r[T]==kind})==n,'Board-unit control')
    links=defaultdict(set); listings=defaultdict(set)
    for x in cross:
        t=x['target_id']; key=x['listing_id']; p=x['parent_target_id']; r=targets[t]
        require(x['NIVEAU']=='WO-MA' and x['row_id']==row_id(x['source_record']),'Source mismatch')
        require(target(x)==t and listing(x)==key and labels_index[key]['target_id']==t,'Assignment mismatch')
        require(x['rio_code']==field(x)==r['rio_code'] and isinstance(r['rio_code'],str),'Incorrect or non-text code')
        require(x[B]==r['board_id'] and x[A]==r['provider_id'] and x[U]==r['unit_code'],'Authority or provider mismatch')
        require(r['parent_target_id']==p and bool(p)==bool(x[F]),'Missing or inconsistent parent')
        if p:
            require(p in targets and targets[p]['kind']==P and targets[p]['board_id']==x[B] and targets[p]['rio_code']==x[F],
                    'Invalid parent link')
        links[t].add(x['row_id']); listings[key].add(x['row_id'])
    for r in reg:
        refs=r['source_rows'].split(', ')
        require(len(refs)==r['source_count'] and set(refs)==links[r['target_id']],'Incomplete target crosswalk')
        require(r['work_status']=='queued' and r['owner']==r['reviewer']=='unassigned','Unexpected assignment in baseline')
        require(r['next_action'] and r['verification_status']=='provisional','Unsupported completion')
        require(r['review_group_id']==(r['parent_target_id'] or r['target_id']),'Invalid review group')
    require(len({x['review_group_id'] for x in reg})==831,'Review group count')
    for r in names:
        require(set(r['source_rows'].split(', '))==listings[r['listing_id']],'Incomplete listing crosswalk')
    require(sum(bool(r['parent_target_id']) for r in reg)==718,'Parent controls')
    require(len(pilots)==len({x['target_id'] for x in pilots})==45,'Historical scope count')
    require({r['programme_id'] for r in pilots}=={f'MA-{x:02d}' for x in range(1,46)},'Pilot IDs')
    for r in pilots:
        require(targets[r['target_id']]['pilot_ids']==r['programme_id'],'Pilot link mismatch')
    for x in scope:
        require(targets[x['anchor_target_id']]['pilot_ids']==x['programme_id'],'Broken pilot anchor')
        require(set(x['source_rows'].split(', '))<=links[x['target_id']],'Pilot row mismatch')
    for x in related:
        require(x['from_target'] in targets and x['to_target'] in targets and x['from_target']!=x['to_target'],'Broken candidate')
    require(Counter(x['date_screen'] for x in reg)=={'all flagged':136,'mixed':7,'no negative signal':1406},'Date controls')
    require(sum(bool(x['date_alerts']) for x in cross)==151,'Date coverage')
    require(len(tables['Additions'])==1,'Baseline changes must stay separate')
    return True

def mutation_checks(tables):
    tests=[('Crosswalk','target_id','P-WRONG'),('Crosswalk','row_id',tables['Crosswalk'][2][0]),
           ('Register','rio_code',60000),('Register','parent_target_id','V-WRONG'),
           ('Register','work_status','accepted'),('Register','source_rows',''),
           ('Pilot links','programme_id','MA-99'),('Scope links','source_rows','R0000')]
    results=[]
    for sheet,col,val in tests:
        data=tables[sheet]; k=data[0].index(col); old=data[1][k]; data[1][k]=val
        try: validate(tables)
        except (ValueError,KeyError) as err: results.append((sheet,col,str(err)))
        else: raise RuntimeError(f'Mutation not caught at {sheet}/{col}')
        finally: data[1][k]=old
    return results

def verify_file(path,expected):
    wb=load_workbook(path,read_only=True,data_only=False)
    require(wb.sheetnames==list(expected),'Sheet mismatch')
    for name,want in expected.items():
        got=[]
        for i,row in enumerate(wb[name].iter_rows(),1):
            require(all(c.data_type not in ('e','f') for c in row),f'Error or formula at {name} row {i}')
            actual=[c.value if c.value is not None else '' for c in row]
            if i>len(want) or actual!=want[i-1]:
                col=next((k for k,(a,b) in enumerate(zip(actual,want[i-1] if i<=len(want) else [])) if a!=b),None)
                raise ValueError(f'{name} row {i} field {want[0][col] if col is not None else "count"} differs')
            got.append(actual)
        require(len(got)==len(want),f'{name} row count')
    wb.close()

def export(tables,dest):
    with tempfile.TemporaryDirectory(prefix='ucr-register-') as tmp:
        tmp=Path(tmp); shutil.copy(HERE/'export.mjs',tmp)
        node=os.environ.get('CODEX_PRIMARY_RUNTIME_NODE','node')
        modules=os.environ.get('CODEX_PRIMARY_RUNTIME_NODE_MODULES',str(HERE/'node_modules'))
        if Path(modules).is_dir(): (tmp/'node_modules').symlink_to(Path(modules).resolve(),target_is_directory=True)
        (tmp/'data.json').write_text(json.dumps(tables,ensure_ascii=False),encoding='utf-8')
        work=tmp/'register.xlsx'
        subprocess.run([node,'export.mjs',str(work)],cwd=tmp,check=True)
        verify_file(work,tables)
        shutil.copyfile(work,dest)
    verify_file(dest,tables)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,default=BASE,help='database directory')
    parser.add_argument('--out',type=Path,default=HERE/'rebuild')
    parser.add_argument('--check',type=Path,help='verify a frozen register without writing')
    parser.add_argument('--csv-only',action='store_true',help='create CSV tables and validation log without Node')
    args=parser.parse_args()
    tables,counts=make(args.base)
    validate(tables)
    invalid=mutation_checks(tables)
    if args.check:
        verify_file(args.check,tables); print('PASS. Frozen register matches all source-derived tables.'); return
    args.out.mkdir(exist_ok=True,parents=True)
    require(args.out.resolve()!=HERE,'Choose a separate output folder. Do not overwrite the supplied baseline.')
    name=args.out/'Admissions-Register.xlsx'
    planned=([args.out/(x+'.csv') for x in tables] if args.csv_only else [name])+[args.out/'Validation.md']
    require(not any(p.exists() for p in planned),'Choose a fresh output folder to protect earlier results.')
    if args.csv_only:
        for s,rows in tables.items():
            with (args.out/(s+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
                csv.writer(f).writerows(rows)
    else:
        export(tables,name)
    summary=report(tables,counts,invalid,args.csv_only)
    (args.out/'Validation.md').write_text(summary,encoding='utf-8')
    print(summary)

def report(tables,counts,invalid,csv_only):
    reg,cross,names,pilots,scope,related=[keyed(tables[s]) for s in ['Register','Crosswalk','Listings','Pilot links','Scope links','Transitions']]
    flags=lambda items,key:Counter(f for x in items for f in x[key].split(', ') if f)
    rc=flags(cross,'review_flags'); rg=flags(reg,'review_flags')
    dates=flags(cross,'date_alerts')
    date_counts=Counter(r['date_screen'] for r in reg)
    listing_diff=flags(names,'catalogue_differences'); group_diff=flags(reg,'listing_differences')
    pairs={k:{(x[B],x[U]) for x in cross if x[T]==k} for k in (P,V)}
    providers=defaultdict(set); code_boards=defaultdict(set)
    for x in cross:
        if x[A]: providers[x[A]].add(x[B])
        if x[C]: code_boards[x[C]].add(x[B])
    mult=sum(len(s)>1 for s in code_boards.values())
    condition_count=sum(x['production_rows'] for x in pilots)
    missing=sum(not x['provider_id'] or not x['rio_code'] for x in reg)
    out=['# Population validation', '', '14 December 2026. Frozen DUO/RIO export of 21 August 2026.', '',
      f'All {len(cross):,} WO-MA rows reconcile to {len(reg):,} provisional investigations. All remain queued. No university catalogue has been treated as complete. No WO-MA rows were excluded. No target has confirmed common rules. There are no additions.','',
      '| Source type | Rows | Board and unit pairs | Targets with providers separated | Local label groups, including blanks |',
      '| --- | ---: | ---: | ---: | ---: |']
    for k in (P,V):
        ids={r['target_id'] for r in reg if r['kind']==k}
        out.append(f"| {k} | {sum(r[T]==k for r in cross):,} | {len(pairs[k])} | {len(ids)} | {sum(n['target_id'] in ids for n in names)} |")
    out+=['',f"Of {sum(counts.values()):,} data records, {sum(counts.values())-len(cross):,} have another NIVEAU. "+', '.join(f'{key} {counts[key]:,}' for key in sorted(counts) if key!='WO-MA')+'. The WO-PM records describe post-initial masters across 98 board and unit pairs. They fall outside this baseline. A bridge into a WO-MA programme belongs with that programme regardless of how the bridge is registered.','',
      '## Identity and scope','',
      f"- The source identifies {len(set(x[B] for x in cross))} boards and {len(providers)} provider IDs. Six joint units each have two providers. One provider ID appears under three boards. Of {len(code_boards)} nonblank recognised programme codes, {mult} span multiple boards.",
      f"- The {len({x['review_group_id'] for x in reg})} initial review groups comprise 816 programme targets with any linked variants plus 15 variants awaiting parent identification. Use these groups to coordinate catalogue checks. Verify each target and every source row separately.",
      f"- {rc['provider_missing']} targets lack a provider, mode and offer ID. Of the 226 programme targets in this set, 150 have linked variants. Retain the 76 others and the 48 variants without providers for catalogue checks.",
      f"- {rg['code_missing']} programme targets ({rc['code_missing']} rows) lack a recognised code. {rg['parent_code_missing']} variants ({rc['parent_code_missing']} rows) lack VARIANT_VAN. The other 718 variants each link to one programme by board and recognised code. {missing} targets in total lack the provider ID, applicable code or both.",
      f"- {rg['multiple_rows']} targets contain multiple rows. Across targets, {group_diff['name']} vary by local name, {group_diff['mode']} by mode, {group_diff['language']} by language and {group_diff['location']} by location code. Within the {len(names):,} local name groups, {listing_diff['English name']} vary by English label, {listing_diff['mode']} by mode, {listing_diff['language']} by language and {listing_diff['location']} by location code. The comparison includes blanks.",
      f"- {rc['location_missing']} rows lack a location code, {rc['language_missing']} lack language, {sum(not x['WEBSITE'] for x in cross):,} lack a website and {sum(not x[FIRST] for x in cross)} lack first intake. A populated website can still be generic.",
      f"- {rc['joint_title']} rows name joint provision, {rc['double_title']} mention double degrees and {rc['partner_listed']} list partners. These checks overlap. Confirm any partner identified via text, catalogues or existing evidence, including the Konstanz option in MA-02.",
      f"- Check {rc['institution_scope']} WO-MA records under four boards whose names indicate universities of applied sciences, {rc['visiting_student_label']} Delft exchange or visiting-student variants and {rc['module_label']} Leiden teaching module rows. Keep all until a dated decision distinguishes degree entry from other participation.",
      f"- {rc['work_signal']} rows signal employment requirements and {rc['study_check_signal']} signal a study choice check. Check the actual rules and exceptions on official university pages.",'',
      '## Duplicate and timing checks','',
      f"- Exact duplicates across all source fields total {len(cross)-len({tuple(x[k] for k in x if k.isupper()) for x in cross})}. Three offer IDs each appear twice under different names. Another {rc['similar_listing']} rows form three pairs with matching unit, provider, labels, mode, language and location but different offering dates. In Maastricht unit 1001O6250, the study choice check indicators also differ.",
      f"- For 1 September 2027, {dates['registration_ended']} rows reach or pass an exclusive registration end, {dates['offering_ended']} an exclusive offering end and {dates['last_entry_earlier']} have an earlier last intake. One registration starts later. These overlap in 147 distinct rows. A parent end affects seven rows, bringing the total to 151 distinct rows. Five last-intake dates equal the reference date and need explicit confirmation.",
      f"- Of {len(reg):,} targets, {date_counts['all flagged']} have date warnings on every row and {date_counts['mixed']} have mixed evidence. The remaining {date_counts['no negative signal']:,} have no negative date signal. An open September intake still requires official confirmation. {rc['registration_after_freeze']} rows start registration after the freeze, {rc['offering_after_freeze']} start an offering later and {rc['first_entry_after_freeze']} have a future first intake relative to the freeze.",
      f"- Transitions records {len(related)} pairs for review. Sixteen pairs match on board, study load, normalised Dutch or international title and contiguous dates. These include fifteen Leiden pairs and one VU pair. Fifteen additional comparisons flag similar or overlapping registrations. Six compare providers of a joint unit. Each pair remains separate pending evidence.",'',
      '## Historical evidence','',
      f"All 40 programme CSV IDs and 11 production IDs ({condition_count} conditions) reconcile. The overlap is MA-04, MA-07, MA-08, MA-22, MA-28 and MA-32. The {len(pilots)} historical IDs map to 34 programme and 11 variant anchors. The {len(scope)-len(pilots)} additional links in Scope links identify narrower listings, related variants or candidate code changes. They add no baseline targets.",'',
      'MA-23 uses the historical 60087 registration. Check 60864 for September 2027. MA-44 uses the new 60 EC Philosophy code 60866, with 60822 retained as a candidate predecessor. Keep the 120 EC Philosophy registration distinct. MA-43 links to variant 1015O6651 under 1001O7540. MA-18 remains attached to Biology and has a separate link to the named variant.','',
      '## Reproduction checks','',
      ('All source controls, key checks and negative tests passed. CSV-only run. No Excel file was produced.' if csv_only else
       'The saved workbook reopened. Every populated and blank field matched the regenerated matrices, including all 78,666 retained DUO fields. Identifiers remain literal text. No formulas or error cells were found.'),
      '', 'The validator rejected each deliberate error below.','', '| Sheet | Altered field | Detection |','| --- | --- | --- |']
    out.extend(f'| {s} | {k} | {v} |' for s,k,v in invalid)
    out+=['','## Frozen input versions','','| Source | SHA-256 |','| --- | --- |']
    out.extend(f'| {k} | `{v}` |' for k,v in FINGERPRINTS.items())
    return '\n'.join(out)+'\n'

if __name__=='__main__': main()
