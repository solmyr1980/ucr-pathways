"""Index every frozen research lead without treating any proposal as proof of a route."""
from collections import Counter, defaultdict
from fnmatch import fnmatchcase
from reconciliation import PRIOR, index, read, require

def build(t):
    routes=index(t['routes'],'scope')
    scopes=defaultdict(list)
    for r in t['applications']:
        scopes[r['rule_id']].append(r['scope'])
    def programme(p):
        return [k for k,v in routes.items() if v['programme_id']==p]
    def within(ids,p):
        return [s for s in ids if routes[s]['programme_id']==p]
    def amendment(*names):
        return [s for n in names for s in scopes['RA2.'+n]]
    # Provider plans often use option names, not database keys. Resolve the item by
    # its frozen file and ordinal, retaining the original direction for comparison.
    cl=scopes['N003.C77.clid']
    english=['N003.C77.eas'+k for k in (
        'p4 p5 p6 p7 o6 o7 hwo5 hwc5 hwo6 hwc6 hwo7 hwc7 king3 king4 king5 king6 king7 '
        'md30 md13 md9 md6 man rdc5 rdo5 rdc6 rdo6 rdc7 rdo7 sa10 sa4 ed ucl dur stand manother').split()]
    feeders={77:(0,6),78:(6,12),79:(12,17),80:(17,21),81:(21,22),82:(22,28),83:(30,31),
             84:(28,30),85:(31,32),86:(32,33)}
    def business(p,provider,direction):
        incoming=direction=='incoming'
        if provider=='LUISS':
            if incoming:
                if p=='MA-66':
                    return [],'H019 excludes Strategic Management from the current incoming call.'
                if p=='MA-57':
                    return ['57-61.F57.Rome.LUISS.202709'],'H011. Check current majors separately from past names.'
                return within(amendment('marketing','analytics','management'),p),'H001 and H006. Match the major to the call, never the title alone.'
            return within(amendment('marketingLoad','financeLoad','managementLoad','internationalLoad'),p),'S020 and TH048–054. Recheck the specific intake, pairing and net load.'
        if provider=='ZSEM':
            return within(amendment('zagreb' if incoming else 'zagrebLoad'),p),'H059–060. The reverse programme and MBA specialisation need independent confirmation.'
        if provider=='EBS':
            return (amendment('ebs') if incoming else scopes['N001.P67.eb']),'H061–062. The exact agreement and home programme remain open.'
        if provider=='EDHEC':
            if incoming:
                return [],'H063. No confirmed EDHEC to Tilburg MSc pairing.'
            return scopes['N001.P67.ed' if p=='MA-67' else 'N001.P68.edhec'],'S027. The Tilburg anchor does not establish an active EDHEC double degree.'
        raise ValueError(provider)
    def match(name,n,p,r):
        provider=r['provider']
        direction=r['direction']
        if name in ('reviewlocal','reviewlocal-supplement','cis','shared'):
            if direction=='local':
                return [r['scope']],'Local inventory. Use the route and its own entry and preparation years.'
            if provider.startswith('Tilburg TSHD CIS'):
                return [r['scope']],'CIS candidate. Compare the proposed term to actual preparation. No inference across terms or cohorts.'
            return [r['scope']],'Candidate provider or direction on the original scope. Programme access and individual course access are separate.'
        if name=='mhost':
            ids=[s for pat in r['scope_pattern'].split('|') for s in programme(p) if fnmatchcase(s,pat)]
            if n==5:return [],'H044. The UM-first historical agreement does not establish a Louvain-first intake.'
            if n in (9,10):
                return ids,'H021–026. The two schools assess the same joint track. An independent reversed sequence is unconfirmed.'
            return ids,'Use the submitted pattern on the named programme only. Host year, recognition and individual selection are separate.'
        if name=='esstreview':
            if n==30:
                return ['N004.S82.host12'],'E034. Obsolete North–South link leads to Commons. Title equivalence and a separate option remain unproven.'
            return [r['scope_pattern']],'E001–034. Check the precise network option, host and version. Reverse capacity is unconfirmed.'
        if name=='supplement':
            if n<=24:
                return [r['branch']],'Network option. A host or co-teacher does not establish an exchange place.'
            if n<=27:
                return ['46.B001-hbo-minor'],'Restricted applied-sciences recommendation. Check the individual sending institution.'
            if n==28:return scopes['N003.C80.hboB'],'L070. Only three named specialisations carry the selection discrepancy.'
            if n==29:return [s for s in programme(p) if '.bu.' in s],'BUas SBM with the MA-14 bachelor list only.'
            if n==30:return ['N004.S85.pm26','N004.S85.pm27','N004.S85.hbo'],'FASoS preparation. Keep the cohort and prior qualification separate.'
            return programme(p),'Institutional lead for the joint degree. Reconcile each role. No new individual route follows from partnership.'
        if name=='tihost':
            if n<=66:return business(p,provider,direction)
            if n in (67,68):return amendment('immitFile'),'H064–066. Joint IMMIT evidence.'
            if n==69:return amendment('item'),'H067. ITEM sequence has a dated alternative.'
            if n<=74:return cl,'H068–070. Consortium member or destination. The allocation is not guaranteed.'
            if n<=76:return [],'Optional summer visit without an established entry consequence.'
            if n<=79:return [],'TH262. Additional certificate after admission without an established progression gate.'
            return [english[n-80]],'H071–079. Use the named mode and duration. Keep own-offer restrictions and version holds.'
        if name=='reviewhost':
            given={1:'52-56.P52.antwerp-UA',2:'52-56.P52.antwerp-UM',3:'52-56.P52.antwerp',
                   4:'52-56.P52.antwerp-UA',6:'52-56.P52.louvain',7:'52-56.P53.dual',8:'52-56.P53.reverse'}
            if n==5:return [],'H044. Louvain-first recruitment does not establish current UM admission.'
            if n in given:return [given[n]],'Check the contractual direction and entry category. Return travel is not a new degree route.'
            if n in (9,10):
                return [s for s in programme(p) if s.startswith('52-56.P54.'+('dpm' if n==9 else 'tue'))],'Feeder assessment precedes recognition at Maastricht.'
            if n in (23,24):return amendment('immitFile'),'H064–066. Test each IMMIT partner separately.'
            if n==25:return amendment('item'),'H067. Check the actual sequence.'
            if n==26:return [],'H067. The historical Turku-first table is insufficient for a present route.'
            if n<=71:return business(p,provider,direction)
            if n<=76:return cl,'H068–070. Consortium role, subject to allocation.'
            if n<=86:
                start,stop=feeders[n]
                return english[start:stop],'H071–079. Preserve own-offer restrictions. Compare separate teaching modes.'
            return amendment('cologne'),'S018. Two admissions and a disputed year order. Do not infer two programmes.'
        raise ValueError(name)
    output=[]
    files=sorted((PRIOR/'inventories').glob('*.csv'))
    for f in files:
        short=f.stem.replace('-inventory','')
        for n,r in enumerate(read(f),1):
            p=r.get('programme_id') or r.get('programmes') or r.get('programme')
            ids,reason=match(short,n,p,r)
            require(reason and (ids or short in ('reviewhost','mhost','tihost')),(short,n))
            for s in sorted(set(ids)) or ['']:
                route=routes.get(s,{})
                require(not s or route['programme_id']==p,(short,n,p,s))
                output.append(dict(inventory=f.name,row=n,programme=p,provider=r['provider'],
                    direction=r['direction'],option=r.get('option') or r.get('branch') or r.get('scope_pattern') or r.get('route',''),
                    proposed_period=r.get('cohort') or r.get('cycle',''),scope=s,
                    preparation=route.get('preparation_start',''),entry=route.get('master_entry',''),
                    status='candidate only' if s else 'no route assigned',qualification=reason))
    require(len({(r['inventory'],r['row']) for r in output})==4817,'Frozen lead lost')
    print('Research lead index',Counter(r['status'] for r in output))
    return output
