from itertools import count, groupby
import re
from lxml import etree as E

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PACKAGE_REL='http://schemas.openxmlformats.org/package/2006/relationships'
ns={'p':P,'a':A}
W,H=12192000,6858000
MASK=re.compile(r'^frame-(\d+)-')
xml=lambda root:E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)

def el(root,tag,**attributes):
    return E.SubElement(root,'{'+P+'}'+tag,attrib={k:str(v) for k,v in attributes.items()})

def shape_info(shape):
    cv=shape.find('./*/p:cNvPr',ns)
    if cv is not None:
        match=MASK.match(cv.get('name',''))
        return (int(match[1]) if match else None,cv)
    return None,None

def group_shapes(tree,shapes,mask,shape_id,stages):
    group=E.Element('{'+P+'}grpSp')
    nv=el(group,'nvGrpSpPr')
    start=next(i for i in range(len(stages)) if mask & (1<<i))
    el(nv,'cNvPr',id=shape_id,name=stages[start])
    el(nv,'cNvGrpSpPr')
    el(nv,'nvPr')
    props=el(group,'grpSpPr')
    transform=E.SubElement(props,'{'+A+'}xfrm')
    positions=[]
    for shape in shapes:
        xf=shape.find('p:spPr/a:xfrm',ns)
        if xf is not None:
            a,b=xf.find('a:off',ns),xf.find('a:ext',ns)
            positions.append(tuple(map(int,(a.get('x'),a.get('y'),b.get('cx'),b.get('cy')))))
    x,y,w,h=0,0,W,H
    if len(positions)==len(shapes):
        x,y=min(p[0] for p in positions),min(p[1] for p in positions)
        w=max(p[0]+p[2] for p in positions)-x
        h=max(p[1]+p[3] for p in positions)-y
    for name,attrs in [('off',{'x':x,'y':y}),('ext',{'cx':max(w,1),'cy':max(h,1)}),
                       ('chOff',{'x':x,'y':y}),('chExt',{'cx':max(w,1),'cy':max(h,1)})]:
        E.SubElement(transform,'{'+A+'}'+name,attrib={k:str(v) for k,v in attrs.items()})
    tree.insert(tree.index(shapes[0]),group)
    for shape in shapes:
        group.append(shape)
    return group

def set_start(node,delay):
    el(el(node,'stCondLst'),'cond',delay=delay)

def target(behavior,shape_id):
    el(el(behavior,'tgtEl'),'spTgt',spid=shape_id)

def add_effect(parent,ids,shape_id,appear,first,fade=True):
    node=el(el(parent,'par'),'cTn',id=next(ids),presetID=10 if appear and fade else 1,
            presetClass='entr' if appear else 'exit',presetSubtype=0,grpId=0,fill='hold',
            nodeType='clickEffect' if first else 'withEffect')
    set_start(node,0)
    effects=el(node,'childTnLst')
    apply=el(effects,'set')
    bhvr=el(apply,'cBhvr')
    set_start(el(bhvr,'cTn',id=next(ids),dur=1,fill='hold'),0)
    target(bhvr,shape_id)
    el(el(bhvr,'attrNameLst'),'attrName').text='style.visibility'
    el(el(apply,'to'),'strVal',val='visible' if appear else 'hidden')
    if appear and fade:
        bhvr=el(el(effects,'animEffect',transition='in',filter='fade'),'cBhvr')
        el(bhvr,'cTn',id=next(ids),dur=240)
        target(bhvr,shape_id)

def timing(root,masks,stage_count,additive=False):
    ids=count(1)
    start=el(root,'timing')
    parent=el(el(el(start,'tnLst'),'par'),'cTn',id=next(ids),dur='indefinite',restart='never',nodeType='tmRoot')
    seq=el(el(parent,'childTnLst'),'seq',concurrent=1,nextAc='seek')
    flow=el(el(seq,'cTn',id=next(ids),dur='indefinite',nodeType='mainSeq'),'childTnLst')
    for step in range(1,stage_count):
        click=el(el(flow,'par'),'cTn',id=next(ids),fill='hold')
        set_start(click,'indefinite')
        batch=el(el(el(click,'childTnLst'),'par'),'cTn',id=next(ids),fill='hold')
        set_start(batch,0)
        effects=el(batch,'childTnLst')
        remainder=1<<(step-1)
        current=1<<step
        off=[sid for sid,mask in masks.items() if mask & remainder and not mask & current]
        on=[sid for sid,mask in masks.items() if mask & current and not mask & remainder]
        assert off or on,step
        if additive:
            assert len(on)==1 and not off,step
        ordered=[(sid,False) for sid in off]+[(sid,True) for sid in on]
        for j,(sid,appear) in enumerate(ordered):
            add_effect(effects,ids,sid,appear,j==0,fade=not additive)
    for condition,event in [('prevCondLst','onPrev'),('nextCondLst','onNext')]:
        cond=el(el(seq,condition),'cond',evt=event,delay=0)
        el(el(cond,'tgtEl'),'sldTgt')
    build=el(start,'bldLst')
    for sid in masks:
        el(build,'bldP',spid=sid,grpId=0)
