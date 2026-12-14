"""Regression examples only. A successful fragment test does not predict admission."""
from common import *
from validate import evaluate,tree,need
import re,collections
rules=json.loads((HERE/'logic.json').read_text())
rows=read_sheet(TEST)
examples=[]
def check(scope,given,want,got):
    if got!=want:raise AssertionError((scope,given,want,got))
    examples.append(dict(scope=scope,inputs=given,expected=want,actual=got,outcome='pass'))
def row(p,rt,c,intake=None):
    vals=[r for r in live(rows) if r['programme_id']==f'MA-{p:02}' and r['route_id']==rt and r['condition_id']==c and (not intake or r['intake']==intake)]
    need(len(vals)==1,'ambiguous or missing '+c)
    return vals[0]
def gate(name,given,want):
    check(name,json.dumps(given,sort_keys=True),want,evaluate(rules[name]['expression'],given))
def floor(r,x):
    need(r['operator']=='min' and r['condition_type']=='required','not a firm minimum')
    return '?' if x is None else 'T' if x>=r['value'] else 'F'
def g(n,rt,c):return row(n,rt,c)['value']
def text(n,rt,c):return row(n,rt,c)['source_rule']
for ec,w in [(7.5,'T'),(7,'F'),(None,'?')]:check('04 related WO methods',str(ec),w,floor(row(4,'related-wo','methods'),ec))
check('04 named Sociology','7.5 EC gate on named route?',False,any(x['route_id']=='named-sociology' and x['condition_id']=='methods' for x in live(rows)))
check('04 bridge','Entrance test','explicit absence',row(4,'eur-premaster','entry-test')['evidence_state'])
check('04 bridge','Dutch WO single gap','open',row(4,'eur-premaster','single-gap')['evidence_state'])
subjects=[x for x in live(rows) if x['programme_id']=='MA-07' and x['choice_group_id']=='track-subjects']
for yes,w in [(['biophysics','neuroscience'],'T'),(['psychonomics','design-statistics'],'T'),(['biophysics','design-statistics'],'F')]:
    flags={x['condition_id']:'T' if x['condition_id'] in yes else 'F' for x in subjects}
    opts=collections.defaultdict(list)
    for x in subjects:opts[x['option_id']].append(x['condition_id'] in yes)
    check('07 complete option',','.join(yes),w,'T' if any(all(v) for v in opts.values()) else 'F')
    gate('CNS',flags,w)
check('07 interview','invitation only','selection',row(7,'dutch-wo-track','interview')['condition_type'])
check('07 English','prior regulation','2026-27 only',row(7,'dutch-wo-track','english-cycle')['cycle_basis'])
for ec,w in [(10,'T'),(9.5,'F'),(None,'?')]:check('08 writing','Recognised EC '+str(ec),w,floor(row(8,'other-dutch-wo','writing'),ec))
check('08 checklist','Public rule, missing items','inaccessible',row(8,'other-dutch-wo','checklist-topics')['evidence_state'])
check('08 pre-master','WO scope','conflict',row(8,'fpn-psychology-premaster','bridge-scope')['evidence_state'])
check('08 specialisation','Simultaneous choices',1,g(8,'other-dutch-wo','single-application'))
cap=g(22,'subject-credit','introductory-cap');minimum=g(22,'subject-credit','subject-credits')
for other,intro,unknown,w in [(48,12,0,'T'),(47,20,0,'F'),(47,12,1,'?'),(49,16,0,'T')]:
    # The unknown credits are relevant, but their introductory status is unknown.
    low=other+min(cap,intro+unknown);high=other+unknown+min(cap,intro)
    check('22 cap inside total',f'nonintro {other}, intro {intro}, level unknown {unknown}',w,'T' if low>=minimum else 'F' if high<minimum else '?')
for rt in ['subject-credit','listed-dutch-media','related-media-degree']:
    check('22 permit override',rt,True,'1 March 2027' in text(22,rt,'permit-deadline'))
check('22 automatic ordinary','No permit',True,'1 June 2027' in text(22,'listed-dutch-media','deadline'))
rt='named-ucr';q=row(28,rt,'advanced-count');e=row(28,rt,'advanced')
need(q['operator']==e['operator']=='stated','invented minimum')
for count,credits,w in [(2,20,'F'),(3,20,'T'),(3,22.5,'?'),(3,15,'F')]:
    # Literal comparisons only. A departure above the stated figures is not an exclusion.
    status=lambda a,b:'T' if a==b else 'F' if a<b else '?'
    gate('UCR',{'ucr-degree':'T','advanced-count':status(count,q['value']),'advanced':status(credits,e['value'])},w)
check('28 named UCR','Legacy titles',True,all(s in text(28,rt,'ucr-degree') for s in ['Social Sciences','Introduction to Psychology','Research Methodology & Statistics I and II','quantitative']))
check('28 assessed route','Thesis or equivalent EC',10,g(28,'dutch-wo-assessed','research-report'))
check('28 general route','Are pool reuse rules explicit?','silent',row(28,'dutch-wo-assessed','credit-reuse')['evidence_state'])
for gap,w in [('advanced psychology','tailored-premaster'),('multivariate statistics','multivariate-summer-school'),('thesis','no such remedy established')]:
    possible=[rt for rt in ['tailored-premaster','multivariate-summer-school'] if gap in text(28,rt,'remedy').split('This remedy')[0] and gap.split()[0].lower() in row(28,rt,'remedy')['applies_if'].lower()]
    check('28 remedy',gap,w,possible[0] if possible else 'no such remedy established')
s=text(28,'tailored-premaster','scope')
for term in ['housing','residence permit']:check('28 tailored bridge',term+' restriction retained',True,term in s)
check('28 summer school','Same restrictions?',True,'does not state' in text(28,'multivariate-summer-school','remedy'))
rt='general-dutch-wo'
for mark,w in [(514,'F'),(515,'T'),(595,'T')]:check('32 current GMAT',mark,w,floor(row(32,rt,'gmat-new-total'),mark))
check('32 higher outcome','Not minimum eligibility','conditional_outcome',row(32,rt,'gmat-new-higher')['condition_type'])
check('32 disclosure','Minimum statistics credits','silent',row(32,rt,'statistics-minimum')['evidence_state'])
for total,writing,out in [(550,4,'T'),(549,4,'F'),(650,3.5,'F')]:
    a=floor(row(32,rt,'gmat-old-total'),total);b=floor(row(32,rt,'gmat-old-writing'),writing)
    check('32 old GMAT nominal thresholds',f'{total}/{writing}',out,'T' if a==b=='T' else 'F')
gate('IB-test',{'portfolio':'T','test-dispatch':'F'},'T')
gate('IB-test',{'portfolio':'F','test-dispatch':'F','gmat-new-total':'T'},'F')
gate('IB-test',{'portfolio':'F','test-dispatch':'T','gmat-new-total':'F','gmat-old-total':'T','gmat-old-writing':'T','old-gmat-validity':'?','gre-reasoning':'F'},'?')
for high,low,statement,new,reason,write,w in [('T','F','T','F','F','F','T'),('F','T','F','F','T','F','F'),('F','T','F','F','T','T','T'),('T','T','T','T','F','F','F')]:
    gate('IB-bridge',dict(high=high,low=low,statement=statement,common='T',new=new,old='F',reason=reason,writing=write),w)
matrix=(P/'evidence/2026-11-08-ma-32.md').read_text()
m={int(y[0]):y[1:] for l in matrix.splitlines() if re.match('^1[3-7][0-9] ',l) for y in [l.split()]}
for v,q,w,ex in [(145,169,3.5,'+'),(145,170,3.5,'++'),(170,145,3.5,'-'),(150,166,3.5,'+'),(150,167,3.5,'++'),(150,167,3,'writing short'),(150,167,None,'unresolved')]:
    wr=floor(row(32,rt,'gre-writing'),w)
    check('32 GRE, other conditions assumed',f'V={v} Q={q} writing={w}',ex,'unresolved' if wr=='?' else 'writing short' if wr=='F' else m[v][q-130])
bridge=[tuple(z.strip() for z in y.split('|')[1:-1]) for y in matrix.split('## Dutch pre-masters')[1].splitlines() if y.startswith('| ')]
for uni,title,w in [('Utrecht University','Banking and Finance',True),('Utrecht University','Banking',False),('University College Roosevelt','Banking and Finance',False)]:
    check('32 exact bridge identity',uni+' / '+title,w,(uni,title) in bridge)
check('32 degree list','Maastricht Business Analytics',True,'| Business Analytics | Universiteit Maastricht |' in matrix.split('### Bachelors (NL)')[1].split('### Masters (NL)')[0])
check('32 named list overlap','Procedure precedence','open',row(32,'listed-nvao','route-overlap')['evidence_state'])
for season,date in [('2027-02','1 November 2026'),('2027-09','1 May 2027')]:
    check('32 non-EU/EEA',season,True,date in row(32,rt,'feb-non-eea' if season=='2027-02' else 'deadline',season)['source_rule'])
check('41 deadline','EU vs EEA category','conflict',row(41,'assessed-wo','deadline')['evidence_state'])
for s in ['Dutch university diploma','resident','31 July']:check('41 joint exception',s,True,s in text(41,'assessed-wo','dutch-date'))
check('41 immigration','Earlier than resident exception',True,'before 1 June' in text(41,'assessed-wo','visa-date'))
check('42 GPA','Not a hard gate','selection',row(42,'assessed-dutch-wo','gpa')['condition_type'])
check('42 background','Not in listed options','open',row(42,'assessed-dutch-wo','unlisted')['evidence_state'])
for calc,proof,w in [(18,9,'T'),(18,8,'F'),(17,9,'F')]:
    gate('proofs',{name:floor(row(43,'related-mathematics',name),x) for name,x in [('calculus-analysis',calc),('rigorous-analysis',proof)]},w)
for c,t in [('pure','Pure Mathematics only'),('gravity','Gravity+ only')]:check('43 track condition',c,t,row(43,'related-mathematics',c)['applies_if'])
check('44 codes','Unresolved transition','conflict',row(44,'assessed-related','identity-cycle')['evidence_state'])
check('44 historical shortfall','Do not project 15 EC rule','2026-27 only',row(44,'assessed-related','historical-small-deficit')['cycle_basis'])
for non,lawful,w in [('T','F','T'),('T','T','F'),('T','?','?'),('F','F','F')]:
    gate('Tilburg',dict(nonEEA=non,lawful=lawful,dutch='T'),w)
for cond,day in [('deadline','before 1 July'),('permit-deadline','by 1 April'),('winter-deadline','before 1 December'),('permit-winter-deadline','by 1 October')]:
    check('45 seasonal wording',cond,True,day in text(45,'other-dutch-wo',cond))
check('45 course list','Site silence','silent',row(45,'other-dutch-wo','english')['evidence_state'])
check('45 historical exemption','Separate cycle','2026-27 only',row(45,'other-dutch-wo','historical-english')['cycle_basis'])

print(len(examples),'rule-fragment checks passed.')
