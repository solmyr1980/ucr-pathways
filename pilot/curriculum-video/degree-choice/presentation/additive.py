"""Build additive click sequences for the two degree slides and the butterfly."""
from collections import defaultdict

import capture as source

r = source.video
slides = source.slides

def apply(index,background,stages,groups,notes):
    count=len(stages)
    slides[index].update(background=background,stages=stages,notes='\n\n'.join(notes),
        objects=[{'op':source.freeze(op),'states':list(range(start,count))}
                 for start in range(count) for op in groups[start]], additive=True)
    assert sum(line.startswith('[Click') for line in notes)==count-1
    assert all(groups[n] for n in range(count))

def curriculum(index,degree,final,stage_names,notes,where,legend_steps):
    groups=defaultdict(list)
    original_tile=r.course_tile
    original_highlight=r.field_highlight
    def tile(i,code,state,opacity,*args,**kwargs):
        if opacity<.99:return
        assert state==degree and code==r.course_grids[degree][i]
        start=len(source.ops)
        original_tile(i,code,state,opacity,*args,**kwargs)
        groups[where(i,code)].extend(source.ops[start:])
        del source.ops[start:]
    r.course_tile=tile
    r.field_highlight=lambda *args:0
    try:
        fixed=source.snapshot('pathways',final)
    finally:
        r.course_tile=original_tile
        r.field_highlight=original_highlight
    legends={round(op[2]-24,3):legend_steps[op[1]]
             for op in fixed if op[0]=='text' and op[3]==646}
    for op in fixed:
        if op[0]=='text' and op[3]==646:
            groups[legend_steps[op[1]]].append(op)
        elif op[0]=='rect' and op[2]==632:
            groups[legends[round(op[1],3)]].append(op)
        else:
            groups[0].append(op)
    # Put the fixed grid behind the course cards that are already visible.
    baseline=[op for op in groups[0] if op[0]=='path']
    groups[0]=baseline+[op for op in groups[0] if op[0]!='path']
    return apply(index,source.background,stage_names,groups,notes)

text=source.script['pathways']
econ={'Economics and business':0,'Maths & statistics':1,'Data science & programming':2}
curriculum(8,0,14.55,['Economics and business','Maths and statistics','Data science and programming','Full curriculum'],
    [text[0],'[Click for Maths and statistics] '+text[1],
     '[Click for Data science and programming] '+text[2],'[Click to show the full six-semester plan.]'],
    lambda i,code:econ.get(r.subject(code,0),3),econ)
ppe={'Economics':0,'Politics':1,'Philosophy':2}
curriculum(9,1,24.8,['Retained courses','Politics','Philosophy'],
    ['Keep some of the maths','[Click for Politics] and make room for politics.','[Click for Philosophy] '+text[4]],
    lambda i,code:1 if i in r.new_politics else 2 if i in r.new_philosophy else 0,ppe)

# Build the exact final curriculum map once. Each wing and the gateway column
# appear as a group. The complete contour is added only at the final step.
groups=defaultdict(list)
original_label=r.label
course_codes={course['code'] for course in r.courses}
def bigger_code(x,y,t,sz=20,*args,**kwargs):
    original_label(x,y,t,8.5 if t in course_codes else sz,*args,**kwargs)
r.label=bigger_code
try:
    butterfly=source.snapshot('butterfly',source.finish('butterfly'))
finally:
    r.label=original_label
tile_steps={}
code_steps={}
for course in r.courses:
    x,y,_,_=course['xy']
    code=course['code']
    step=2 if 'GATE' in code else 3 if x>701 else 1
    tile_steps[(round(239+.825*x,4),round(152+.71*y,4))]=step
    code_steps[code]=step
labels={'Left wing':1,'Open courses':1,'Spine':2,'Gateways':2,
        'Right wing':3,'Gateway-dependent courses':3}
for op in butterfly:
    if op[0]=='rect':
        step=tile_steps[op[1:3]]
        groups[0].append((*op[:5],'#675965',.32,False,0))
        groups[step].append(op)
    elif op[0]=='text':
        groups[code_steps.get(op[1],labels.get(op[1],0))].append(op)
    elif op[0]=='path' and op[2] in ('#311c2b','#f7d5b3'):
        groups[3].append(op)
    elif op[0]=='path' and op[2]=='#AE8B9F':
        groups[2].append(op)
    else:
        groups[0].append(op)
assert sum(op[0]=='path' and op[2]=='#f7d5b3' for op in groups[3])==4

apply(15,source.background,['Six clusters','Left wing and open courses','Spine and gateways','Right wing and complete outline'],
    groups,['[Click for the left wing] '+source.script['butterfly'][0],
            '[Click for the gateways] '+source.script['butterfly'][1],
            '[Click for the right wing and outline] '+source.script['butterfly'][2]])
