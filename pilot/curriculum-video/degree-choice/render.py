from pathlib import Path
import sys,math,json,subprocess,functools,random,bisect
import cairocffi as C
from PIL import Image
from functools import lru_cache
from math import sin,cos,pi
d=Path(__file__).resolve().parent
data=json.loads((d/'data.json').read_text()); timing=json.loads((d/'timing.json').read_text())
dots={int(k):v for k,v in data['dots'].items()}
inst={r[0]:r[1:] for r in data['inst']}; courses=data['coursemap']; names=data['names']
institution_labels = {
    'uva': ('University of', 'Amsterdam'),
    'rug': ('Groningen',),
    'leiden': ('Leiden',),
    'radboud': ('Nijmegen',),
    'uu': ('Utrecht University',),
    'vu': ('Vrije Universiteit', 'Amsterdam'),
    'um': ('Maastricht',),
    'tilburg': ('Tilburg',),
    'eur': ('Rotterdam',),
    'wur': ('Wageningen',),
    'tud': ('Delft',),
    'tue': ('Eindhoven',),
    'ou': ('Open', 'University'),
    'ut': ('Twente',),
    'pthu': ('Protestant', 'Theology'),
    'uvh': ('Humanistic', 'Studies'),
    'tua': ('Apeldoorn', 'Theology'),
    'tuu': ('Utrecht', 'Theology'),
}
W,H=1920,1080;SX=W/1280; FPS=24
paper='#FAF8F1';ink='#28232D';plum='#491E34';muted='#625C64';linec='#D6CEC9';wh='#FFFCF5';dust='#F1E7DE';pale='#DDCFD5';dark='#351B2F'
blue='#345D7C';copper='#A4542D';green='#147363';lilac='#866B8D';cols=[blue,copper,green,lilac]
types=['One main field or profession','A prescribed combination','Liberal arts and sciences','Mixed structures']
fonts=['Liberation Sans','Noto Serif Display']
def clamp(x):return min(1,max(0,x))
def ease(x): x=clamp(x);return x*x*(3-2*x)
def E(t,a,b):return ease((t-a)/max(.001,b-a))
@lru_cache(3000)
def rgb(s):return tuple(int(s[j:j+2],16)/255 for j in [1,3,5])
def mix(a,b,p):
 aa,bb=rgb(a),rgb(b);return '#'+''.join('%02x'%round((x+(y-x)*p)*255) for x,y in zip(aa,bb))
def source(col,alpha=1):ctx.set_source_rgba(*rgb(col),clamp(alpha))
def paint(col):source(col);ctx.paint()
def rect(x,y,w,h,c,alpha=1):
 if alpha<=0 or w<=0 or h<=0:return
 source(c,alpha);ctx.rectangle(x,y,w,h);ctx.fill()
def circle(x,y,r,col,alpha=1,stroke=False,width=1):
 if r<=0 or alpha<=0:return
 source(col,alpha);ctx.arc(x,y,r,0,2*pi)
 if stroke:ctx.set_line_width(width);ctx.stroke()
 else:ctx.fill()
def line(x,y,X,Y,col,width=1,a=1):
 if a<=0:return
 source(col,a);ctx.set_line_width(width);ctx.move_to(x,y);ctx.line_to(X,Y);ctx.stroke()
def font(sz,f,b):
 ctx.select_font_face(fonts[f],C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if b else C.FONT_WEIGHT_NORMAL);ctx.set_font_size(sz)
def label(x,y,s,sz=20,col=ink,f=0,b=False,align='left',a=1,maxw=None):
 if a<=0:return
 font(sz,f,b);ext=ctx.text_extents(s);w=ext[4]
 if maxw and w>maxw:sz*=maxw/w;font(sz,f,b);w=ctx.text_extents(s)[4]
 dx={'left':0,'center':w/2,'right':w}[align];source(col,a);ctx.move_to(x-dx,y);ctx.show_text(s)
def rule(x1,x2,y,a=1):line(x1,y,x2,y,linec,1,a)
def lines(x,y,ss,size,space,**kwargs):
 for k,s in enumerate(ss):label(x,y+k*space,s,size,**kwargs)
def bez(x0,y0,x1,y1,x2,y2,x3,y3,color,w=1,a=1):
 source(color,a);ctx.set_line_width(w);ctx.move_to(x0,y0);ctx.curve_to(x1,y1,x2,y2,x3,y3);ctx.stroke()
def blendlayer(a,draw):
 if a<=0:return
 if a>=1:draw();return
 ctx.push_group();draw();ctx.pop_group_to_source();ctx.paint_with_alpha(a)
def head(s,sub=''):
 label(51,62,s,40,ink,1,maxw=1170)
 if sub:label(52,101,sub,20,muted)
 rule(52,1228,126)
def large(x,y,s,sz,color=ink):label(x,y,s,sz,color,1)
def ease_at(t,x):return E(t,x,x+.65)
def count_label(x,y,count,total,col,caption):
 large(x,y,str(count),79,col);label(x+(164 if count>=100 else 103),y-5,'/ '+str(total),30,muted);label(x,y+36,caption,22,ink)
def sideleft():line(757,150,757,651,linec)
def institution_label(key, x, y, radius, size, gap, alpha=1):
    baseline = y + radius + gap
    # Alternate the smallest circles' labels between two levels.
    if key in ('ut', 'uvh', 'tuu'):
        baseline += 31
        line(x, y+radius+4, x, baseline-size-3, muted, .75, .6*alpha)
    lines(x, baseline, institution_labels[key], size, size+2,
          col=muted, b=True, align='center', a=alpha)

def mapview(key,t,cues,duration):
 active={'field':0,'prescribed':1,'las':2}.get(key,-1)
 for j,(k,(_,cx,cy,r)) in enumerate(inst.items()):
  p=E(t,.06*j,.06*j+1.0) if key=='landscape' else 1
  if p==0:continue
  rr=r*p; circle(cx,cy,rr,'#F1EDE6',.95);circle(cx,cy,rr,'#C8C1BB',.95,True,1)
  institution_label(k,cx,cy,r,15,20,p)
 cutoff=cues[1][0] if len(cues)>1 else 2
 for i,q in dots.items():
  k=q['k'];_,cx,cy,r=inst[k];cat=q['category']
  p=E(t,cutoff-.4+(i%11)*.065,cutoff+.8+(i%11)*.065) if key=='landscape' else 1
  if p==0:continue
  x=cx+(q['x']-cx)*p;y=cy+(q['y']-cy)*p
  if key in ('landscape','before'):co=cols[cat]
  else:
   target=cols[cat] if active==cat else '#D6D2CA'
   prev=cat if key=='field' else (0 if key=='prescribed' else 1)
   prior=cols[cat] if key=='field' or prev==cat else '#D6D2CA';co=mix(prior,target,E(t,0,.75))
  circle(x,y,(3.45 if active==cat else 3.02)*p,co)
 for i in ({'field':[],'prescribed':[],'las':[]}.get(key,[])):
  q=dots[i];p=E(t,.5,1.3);circle(q['x'],q['y'],6.5,cols[active],p,True,1.35)
def exlist(t,entries,x,y,h,c):
 for j,(sa,sb) in enumerate(entries):
  p=E(t,.4+.29*j,1.18+.29*j);yy=y+j*h
  line(x,yy+13,x+397,yy+13,linec,1,p)
  label(x+(1-p)*13,yy,sa,22,ink,b=True,a=p,maxw=318)
  label(x+397,yy,sb,16,c,align='right',a=p,maxw=83)
def question(t,scene):
 paint(dark);p=E(t,0,.8)
 label(64,146,'Choosing a bachelor’s degree',22,'#D5B8C5',b=True,a=p)
 lines(60,279,['Which degree','should you choose?'],67,89,col=wh,f=1,a=p)
 sep=scene['cues'][1][0];q=E(t,sep-.2,sep+1.15)
 lines(65,518,['How much do you want to decide','before you start?'],29,42,col='#DED2D9',a=q)
 # Three widening branches foreshadow the choice students will see on the map.
 for j,col in enumerate(['#96B8D2','#DA9D73','#73B5A7']):
  ox=875;oy=343;ex=1158;ey=205+142*j
  for k in range(23):
   frac=k/22;z=E(t,.25+frac*1.9,.9+frac*1.9)
   xx=ox+(ex-ox)*frac; yy=oy+(ey-oy)*ease(frac)
   circle(xx,yy,(2.8+3*frac)*z,col,.8)
  for k in range(7):
   angle=k*2*pi/7;tiny=E(t,1.6+k*.12,2.8+k*.12);circle(ex+tiny*23*cos(angle),ey+tiny*23*sin(angle),3.9*tiny,col)
 circle(875,343,10,wh,p)
def land(t,s):
 paint(paper);head('A map of Dutch bachelor’s programmes','Each circle groups the entries for one university.')
 mapview('landscape',t,s['cues'],s['end']-s['start']);sideleft()
 p=E(t,.1,1.1);large(801,257,'18',86,plum);label(804,296,'universities on the map',24,ink)
 q=E(t,s['cues'][1][0]-.2,s['cues'][1][0]+1);label(801,427,'454',88,plum,1,a=q);label(803,466,'programmes and routes',24,ink,a=q)
 for j,(lab,c) in enumerate(zip(['Main field','Prescribed mix','Liberal arts and sciences','Mixed structure'],cols)):
  y=532+j*31;circle(809,y-6,4.7,c,q);label(825,y,lab,17,muted,a=q);label(1195,y,str([272,166,12,4][j]),18,ink,b=True,align='right',a=q)
def link_example(i,t,when,until,endpoint,col):
 a=E(t,when-.35,when+.75)*(1-E(t,until-.5,until+.1))
 if a<=0:return
 q=dots[i];sx=q['x'];sy=q['y'];ex,ey=endpoint
 circle(sx,sy,7.8,col,a,True,2);circle(sx,sy,10+5*(.5+.5*cos((t-when)*2.9)),col,.28*a,True,1)
 # Trace a single path to the programme currently being discussed.
 p=E(t,when-.28,when+1.05)
 source(col,.72*a);ctx.set_line_width(1.7);ctx.move_to(sx,sy)
 for j in range(1,42):
  f=p*j/41;u=1-f
  xx=u**3*sx+3*u*u*f*(sx+115)+3*u*f*f*(ex-88)+f**3*ex
  yy=u**3*sy+3*u*u*f*sy+3*u*f*f*ey+f**3*ey
  ctx.line_to(xx,yy)
 ctx.stroke();circle(ex,ey,3.5*p,col,a)

def category(t,s):
    k=s['key']
    title,sub,n,colour,caption={
      'field':('Choose a main field','You choose the discipline or profession when you apply.',272,blue,'One main field or profession'),
      'prescribed':('Choose a combination','The programme specifies which disciplines go together.',166,copper,'A prescribed combination'),
      'las':('Choose the subjects yourself','Liberal Arts and Sciences lets you combine subjects across academic domains.',12,green,'Liberal Arts and Sciences')
    }[k]
    paint(paper);head(title,sub);mapview(k,t,s['cues'],s['end']-s['start']);sideleft()
    x=791;count_label(x,254,n,454,colour,caption)
    cue=s['cues'][1][0];p=E(t,cue-.5,cue+.35)
    if k=='field':
        # Erasmus Economics and Business Economics, also linked in the later overview.
        ctx.new_path()
        link_example(10,t,word_start('field','economics'),s['end']-s['start']+2,(x-12,354),colour)
        for i,subject in enumerate(['Economics','Psychology','Law','History','Biology']):
            y=361+i*56
            label(x,y,subject,25,colour if i==0 else muted,b=i==0,a=E(t,.3+i*.13,1+i*.13))
            rule(x,1212,y+16)
    elif k=='prescribed':
        for i,(name,instname) in enumerate([
            ('Philosophy, Politics and Economics', 'Vrije Universiteit Amsterdam'),
            ('Psychology & Technology', 'Eindhoven University of Technology'),
            ('Computational Social Science', 'University of Amsterdam'),
        ]):
            y=362+i*86;q=E(t,.3+i*.2,1.1+i*.2)
            label(x,y,name,22,ink,b=True,a=q,maxw=419)
            label(x,y+28,instname,18,colour,a=q);rule(x,1212,y+41,q)
        link_example(111,t,cue,s['end']-s['start']+2,(x-12,355),colour)
    else:
        label(x,362,'University College Utrecht',21,colour,b=True,a=p)
        for i,(domain,discipline) in enumerate([('Arts and Humanities','Philosophy'),('Social Sciences','Economics'),('Sciences','Environmental science')]):
            y=424+i*68;q=E(t,cue-.1+i*.54,cue+.65+i*.54)
            label(x,y,domain,18,muted,a=q);label(1214,y,discipline,24,ink,1,align='right',a=q);rule(x,1214,y+18,q)
        link_example(374,t,cue,s['end']-s['start']+2,(x-12,354),colour)
network = json.loads((d/'network.json').read_text())
all_words = json.loads((d/'words.json').read_text())
def word_start(scene, word):
    return next(start for token,start,_ in all_words[scene] if token==word)

# Status zero marks an ordinary comparison based on a verified external pathway.
compared = {i for i,z in dots.items() if i != 373 and z['status'] == 0}
# The four-option overview fades the earlier map backdrop under its three links.
overview_backdrop = {i for i,z in dots.items() if i != 373 and z['status'] < 2}
bundle_members = {key:sorted(i for i in compared if dots[i]['k']==key) for key in inst}
map_anchor = (842,307)

def net_position(x,y):
    return 20+x*.855, 18+y*.89

def map_background():
    for _,cx,cy,r in inst.values():
        x,y=net_position(cx,cy)
        circle(x,y,r*.855,'#F1EDE6')
        circle(x,y,r*.855,'#D2C9C0',1,True,.9)

def map_labels():
    for key,(_,cx,cy,r) in inst.items():
        x,y=net_position(cx,cy)
        institution_label(key,x,y,r*.855,14,17)

def map_dots(time,fade=1,selected=compared):
    for i,z in dots.items():
        pos=net_position(z['x'],z['y'])
        on=E(time,.15+(i%19)*.058,1.2+(i%19)*.058)*fade if i in selected else 0.
        circle(*pos,2.65+.48*on,mix('#CEC8C0',green,on))

def ucr_disc(x,y,r,alpha=1):
    circle(x,y,r,plum)
    label(x,y+9,'UCR',29,wh,b=True,align='center',a=alpha)

def roosevelt(t,s):
    paint(paper);head('Where does UCR fit on this map?','University College Roosevelt')
    map_background();map_dots(0);map_labels()
    pos=net_position(dots[373]['x'],dots[373]['y'])
    p=E(t,.25,2.7)
    ucr_disc(pos[0]+p*(map_anchor[0]-pos[0]),pos[1]+p*(map_anchor[1]-pos[1]),4+p*39,p)
    label(906,316,'Middelburg',35,plum,1,a=E(t,1.6,2.7))

def network_edge(start,end,t,colour,width,alpha,bend=0):
    if alpha<=0 or t<=0:return
    x,y=start;ex,ey=end;mid=x+(ex-x)*.52
    def interp(p,q):return tuple(a+(b-a)*t for a,b in zip(p,q))
    a,b,c=interp(start,(mid,y+bend)),interp((mid,y+bend),(mid,ey+bend)),interp((mid,ey+bend),end)
    l,r=interp(a,b),interp(b,c)
    bez(x,y,*a,*l,*interp(l,r),colour,width,alpha)

def bundles(t):
    # One strand starts at each qualifying external programme. Strands from
    # the same university follow a narrow shared corridor into the UCR node.
    end_x,end_y=map_anchor
    for k,ids in bundle_members.items():
        _,cx,cy,radius=inst[k]
        bx,by=net_position(cx+radius+18,cy)
        for index,i in enumerate(ids):
            source_pos=net_position(dots[i]['x'],dots[i]['y'])
            offset=(index-(len(ids)-1)/2)*.36
            knot=(bx,by+offset)
            born=.12+(i%19)*.058
            network_edge(source_pos,knot,E(t,born,born+.85),green,.87,.23)
            network_edge(knot,(end_x-34,end_y+offset*.65),E(t,born+.65,born+2.15),green,.85,.097)

def example_patterns(t):
    # These selected directional links are drawn over the full coverage network.
    chosen=[(0,[35,162,281],(720,454),green,'Ecology',2.75),
            (3,[9],(720,509),blue,'Economics & optimisation',5.1),
            (4,[9],(720,549),blue,'Predictive modelling',5.4),
            (5,[9],(720,589),blue,'Quantitative economics & finance',5.7)]
    for row,ids,endpoint,col,title,start in chosen:
        available={edge['programme'] for edge in network[row]['links']}
        assert set(ids)<=available and set(ids)<=compared
        for j,i in enumerate(ids):
            z=dots[i];pos=net_position(z['x'],z['y'])
            progress=E(t,start+.16*j,start+.16*j+1)
            network_edge(pos,endpoint,progress,col,1.7,.72,(-20+20*j) if row==0 else 0)
            circle(*pos,5.2,col,progress,True,1.65)
        alpha=E(t,start+.45,start+1.03)
        circle(*endpoint,4.2,col,alpha)
        label(endpoint[0]+15,endpoint[1]+6,title,18,col,a=alpha)

def coverage(t,s):
    paint(paper);head('UCR in the Dutch bachelor landscape','Programmes and routes with a related academic focus at UCR')
    map_background();bundles(t);map_dots(t);example_patterns(t);map_labels()
    ucr_disc(*map_anchor,43)
    p=E(t,.15,1)
    label(920,242,'More than',42,green,1,a=p)
    label(912,347,'300',115,green,1,a=p)
    lines(920,393,['of 436 bachelor’s programmes','and routes reviewed'],20,27,col=muted,a=p)

bridge_examples=[(10,'Economics','One main field','focus',blue),
                 (111,'Philosophy, politics and economics','A prescribed combination','follow',copper),
                 (374,'Philosophy, economics and environmental science','Your own combination · University College Utrecht example','choose',green)]
def examples(t,s):
    paint(paper);head('Four ways to shape a degree at UCR','Three examples from the Dutch bachelor landscape')
    map_background();map_dots(5,1-.79*E(t,0,.8),overview_backdrop);map_labels()
    for j,(i,title,caption,word,col) in enumerate(bridge_examples):
        start=next(a for w,a,_ in all_words['examples'] if w==word)-.45
        y=255+j*119
        z=dots[i];pos=net_position(z['x'],z['y'])
        p=E(t,start,start+.90)
        network_edge(pos,(753,y-10),p,col,2.5,.85,19*(j-1))
        circle(*pos,7,col,p,True,2)
        circle(753,y-10,5,col,p)
        if i==374:
            lines(778,y-2,['Philosophy, economics and','environmental science'],29,32,col=ink,f=1,a=p)
            label(779,y+59,caption,17,col,a=p,maxw=437)
        else:
            label(778,y,title,30,ink,1,a=p,maxw=431)
            label(779,y+32,caption,20,col,a=p)
    question_cue = next(a for word,a,_ in all_words['examples'] if word=='question')
    fourth = E(t, question_cue-.35, question_cue+.45)
    line(753,596,753,628,plum,3,fourth)
    label(778,621,'Build around a question or interest',30,plum,1,a=fourth,maxw=443)
    # Let the viewer see the destination before the first spoken example arrives.
    label(779,163,'University College Roosevelt',20,plum,b=True)

# All changes refer to fixed positions in the four validated schedules.
pathway_plans = json.loads((d/'schedules.json').read_text())['programmes']
course_grids = [
    [c['code'] for sem in plan['schedule']['semesters'] for c in sem['courses']]
    for plan in pathway_plans
]
swaps = [
    [i for i in range(24) if old[i] != new[i]]
    for old, new in zip(course_grids, course_grids[1:])
]
politics = {'GOSPOLI112','GOSPOLI212','GOSPOLI311','GOSPOLI312','GOSPOLI313'}
new_politics = [i for i in swaps[0] if course_grids[1][i] in politics]
new_philosophy = [i for i in swaps[0] if i not in new_politics]
palette = {
    'Economics':'#386584', 'Economics and business':'#386584', 'Business & finance':'#8F602F', 'Maths & statistics':'#645789',
    'Data science & programming':'#427881', 'Philosophy':'#845577', 'Politics':'#A45037',
    'Environmental science':'#28776A', 'Other':'#A39B93', 'Retained courses':'#9A928D',
    'New courses':'#136A60'
}
legends = [
    ['Economics and business','Maths & statistics','Data science & programming'],
    ['Economics','Politics','Philosophy'],
    ['Philosophy','Economics','Environmental science'],
    ['Retained courses','New courses'],
]
def subject(code, stage):
    if stage==0 and code!='BENGATE102' and code.startswith(('BENECON','BENBUSI','BENGATE')):
        return 'Economics and business'
    if code.startswith('BENECON'): return 'Economics'
    if code.startswith('ENS'): return 'Environmental science'
    if code in politics: return 'Politics'
    if code.startswith(('GOSPHIL','GOSPOLI111')): return 'Philosophy' if stage else 'Other'
    if code in ('DISGATE102','BENGATE102','HCBPSYC211') or code.startswith('DISMATH'): return 'Maths & statistics'
    if code.startswith('DIS'): return 'Data science & programming'
    if code.startswith(('BENGATE','BENBUSI')): return 'Business & finance'
    return 'Other'

course_titles = {c['code']: c['name'] for p in pathway_plans for semester in p['schedule']['semesters'] for c in semester['courses']}
words = all_words['pathways']
economics_highlights = [
    (0., 'Economics and business'),
    (next(a for w,a,_ in words if w=='maths'), 'Maths & statistics'),
    (next(a for w,a,_ in words if w=='data'), 'Data science & programming'),
]
pathways_timing = next(scene for scene in timing if scene['key']=='pathways')
bridge_start, question_end = pathways_timing['cues'][6]
zeeland_start = next(t for t in pathways_timing['sentences'] if bridge_start < t < question_end)
flood_cue = pathways_timing['cues'][-1][0]
flood_words={word:start for word,start,_ in words if start>=flood_cue}
flood_reveals={
    'ENSENVI211':flood_words['geographic'],
    'ENSSUST111':flood_words['climate'],
    'GOSGATE102':flood_words['law'],
    'GOSPOLI312':flood_words['political'],
    'GOSSOCI215':flood_words['sociology'],
    'MCCCOMM212':flood_words['communication'],
}
def field_highlight(field,t,s):
    ppe,phil,env=[cue[0] for cue in s['cues'][3:6]]
    if t<ppe:
        order = economics_highlights+[(s['cues'][2][1]+.32,None)]
        for (start,name),(end,_) in zip(order,order[1:]):
            if name==field:return E(t,start,start+.24)*(1-E(t,end-.14,end+.12))
    if field=='Politics':return E(t,ppe+1.65,ppe+2.3)*(1-E(t,phil,phil+.54))
    if field=='Philosophy':return E(t,phil+.11,phil+.76)*(1-E(t,env-.95,env-.4))
    if field=='Environmental science':return E(t,env+1.91,env+2.7)*(1-E(t,zeeland_start-.65,zeeland_start))
    return 0

@lru_cache(maxsize=None)
def course_lines(title):
    # Keep words intact. Balance the two lines when a title exceeds the card width.
    tokens=title.split()
    for size in (20,19,18,17):
        font(size,0,False)
        measure=lambda text:ctx.text_extents(text)[4]
        if measure(title)<=232:return size,(title,)
        balanced=[]
        for i in range(1,len(tokens)):
            first=' '.join(tokens[:i]);second=' '.join(tokens[i:])
            widths=[measure(first),measure(second)]
            if max(widths)<=232:balanced.append((abs(widths[0]-widths[1]),(first,second)))
        if balanced:return size,min(balanced)[1]
    raise ValueError(f'Course title does not fit: {title}')

def slot_position(i):
    term,slot = divmod(i,4)
    return 152+slot*270,164+term*73

def course_tile(i, code, state, opacity, question_progress=0, introduced=False):
    if opacity<=0:return
    x,y=slot_position(i)
    width,height=260,60
    field=subject(code,state)
    accent=palette[field]
    emphasis=field_highlight(field,scene_clock,grid_scene)
    if introduced:
        accent=palette['New courses'];bg=mix(paper,accent,.90);fg=wh
    else:
        focus=field in legends[min(state,2)]
        accent=mix('#ACA49D',accent,1 if focus else .35)
        accent=mix(accent,'#A59C95',question_progress*.82)
        bg=mix(paper,accent,(.31 if focus else .17)*(1-question_progress*.28))
        bg=mix(bg,accent,emphasis*.93)
        lum=sum(w*((v+.055)/1.055)**2.4 for v,w in zip(rgb(bg),(.2126,.7152,.0722)))
        fg=ink if lum>.23 else wh
    rect(x,y,width,height,bg,opacity)
    rect(x,y,4+3*emphasis,height,accent,opacity)
    size,titles=course_lines(course_titles[code])
    for j,text in enumerate(titles):
        baseline=y+height/2+size*.34+(j-(len(titles)-1)/2)*(size+1)
        label(x+13,baseline,text,size,fg,a=opacity)

def pathway_legend(stage, t, s):
    left=152
    for field in legends[stage]:
        alpha=1
        if stage==0:
            begin=dict((name,start) for start,name in economics_highlights)[field]
            alpha=E(t,begin,begin+.42)
        if stage==1 and field=='Politics':alpha=E(t,s['cues'][3][0]+1.45,s['cues'][3][0]+2.1)
        if stage==1 and field=='Philosophy':alpha=E(t,s['cues'][4][0],s['cues'][4][0]+.65)
        if stage==2 and field=='Environmental science':alpha=E(t,s['cues'][5][0]+1.9,s['cues'][5][0]+2.8)
        if stage==3 and field=='New courses':alpha=E(t,s['cues'][7][0],s['cues'][7][0]+.7)
        hot=field_highlight(field,t,s)
        if hot:rect(left-6,625,30+len(field)*12,35,mix(paper,palette[field],.17),hot*alpha)
        rect(left,632,14,14,palette[field],alpha)
        label(left+24,646,field,20,ink,b=True,a=alpha)
        font(20,0,True)
        left+=24+ctx.text_extents(field)[4]+42

def pathways(t,s):
    global scene_clock,grid_scene
    scene_clock,grid_scene=t,s
    paint(paper)
    cues=s['cues']
    ppe,philosophy,environment=(c[0] for c in cues[3:6])
    question=zeeland_start
    stage=int(t>=ppe)+int(t>=environment)+int(t>=question)
    titles=['A degree built around economics and quantitative skills','Philosophy, politics and economics',
            'Philosophy, economics and environmental science',pathway_plans[3]['label']]
    start=[0,ppe,environment,question][stage]
    tt=E(t,start,start+.58)
    label(53,51,'University College Roosevelt',20,muted,b=True)
    label(52,116,titles[stage],45,plum,1,a=tt,maxw=1175)
    rule(53,1227,147)
    for term in range(6):
        _,y=slot_position(term*4)
        label(45,y+35,'Semester '+str(term+1),18,muted,b=True)
    for i in range(24):
        x,y=slot_position(i)
        source('#BBAFA9',1)
        ctx.rectangle(x+.5,y+.5,259,59);ctx.set_line_width(1.2);ctx.stroke()
        if stage==0:
            code=course_grids[0][i]
            starts={name:start for start,name in economics_highlights}
            begin=starts.get(subject(code,0),cues[2][1]+.04)
            course_tile(i,code,0,E(t,begin,begin+.58))
        elif stage==1:
            if i not in swaps[0]:
                course_tile(i,course_grids[1][i],1,1)
                continue
            alpha=1-E(t,ppe+.10,ppe+1.13)
            course_tile(i,course_grids[0][i],0,alpha)
            group=new_politics if i in new_politics else new_philosophy
            begin=ppe+1.65 if i in new_politics else philosophy+.04
            offset=group.index(i)*.10
            course_tile(i,course_grids[1][i],1,E(t,begin+offset,begin+offset+.64))
        elif stage==2:
            if i in swaps[1]:
                course_tile(i,course_grids[1][i],1,1-E(t,environment+.18,environment+1.22))
                begin=environment+1.91+swaps[1].index(i)*.11
                course_tile(i,course_grids[2][i],2,E(t,begin,begin+.68))
            else:course_tile(i,course_grids[2][i],2,1)
        else:
            soften=E(t,question+.65,question+2.1)
            if i in swaps[2]:
                course_tile(i,course_grids[2][i],2,1-E(t,question+.65,question+2.1))
                code=course_grids[3][i]
                begin=flood_reveals[code]
                course_tile(i,code,3,E(t,begin,begin+.24),introduced=True)
            else:course_tile(i,course_grids[2][i],2,1,question_progress=soften)
    pathway_legend(stage,t,s)


def how(t,s):
 paint(dark);p=E(t,0,.6);label(640,368,'How does UCR make room for so many pathways?',68,wh,1,align='center',a=p,maxw=1160)
 line(573,421,707,421,'#D598AA',2,p)
def node(x,y,s,co=wh,r=7,alpha=1):
 circle(x,y,r,co,alpha);label(x,y+39,s,21,co,align='center',a=alpha)
def standard(t,s):
 paint(dark);label(62,77,'One way to structure a degree',42,wh,1,maxw=1170)
 a=E(t,1.3,2.4);b=E(t,2.8,3.9);e=E(t,4.1,5.2)
 preparation=word_start('pyramid','earlier')
 standing=word_start('pyramid','stand')
 independent=E(t,standing,standing+.55)
 # A shared branch represents examples of specialisation, without implying prerequisites for individual titles.
 cx=640;bt=570;mi=409;top=241
 for x in (439,841):
  line(cx,bt,cx+(x-cx)*b,bt+(mi-bt)*b,'#B7A4B1',2,b)
 for a1 in (439,841):line(a1,mi,a1,mi-(mi-321)*e,'#B7A4B1',1.7,e)
 line(232,321,1048,321,'#B7A4B1',1.7,e)
 for x in [232,505,777,1048]:
  opacity=e*(1-independent) if x==1048 else e
  line(x,321,x,321+(top-321)*e,'#B7A4B1',1.7,opacity)
 label(640,203,'Specialised subjects',25,wh,align='center',a=e)
 for x,st in [(232,''),(505,''),(777,''),(1048,'')]:
  circle(x,top,8,'#F2C8A5',e);label(x,top-28,st,20,'#F5DDC8',align='center',a=e,maxw=240)
 for x,st in [(439,''),(841,'')]:
  circle(x,mi,8,'#E7BCCB',b)
 node(cx,bt,'Introductory study',wh,8,a)
 label(64,683,'Illustrative progression',17,'#D0BFC9')
 if t>=preparation:
  path=[(232,top),(232,321),(439,321),(439,mi),(cx,bt)]
  length=sum(math.dist(start,end) for start,end in zip(path,path[1:]))
  traced=length*E(t,preparation,preparation+.9)
  opacity=1-.72*E(t,standing,standing+.45)
  ctx.save()
  ctx.set_dash([traced,length+1]);ctx.set_line_width(3.2);source('#F2C8A5',opacity)
  ctx.move_to(*path[0])
  for point in path[1:]:ctx.line_to(*point)
  ctx.stroke();ctx.restore()
  circle(232,top,13,'#F2C8A5',opacity,True,1.5)
 if independent>0:
  circle(1048,top,13+3*independent,'#ABD9C9',independent,True,1.8)
  circle(1048,top,8,'#ABD9C9',independent)
def hourglass(t,s):
 paint(dark);label(61,78,'How UCR organises its curriculum',44,wh,1)
 u=E(t,.1,3.3);mid=E(t,2.7,4.8);spin=E(t,s['cues'][1][0]-.1,s['cues'][1][0]+2.4)
 ctx.save();ctx.translate(640,379);ctx.rotate(spin*pi/2)
 # The silhouette shows the broad upper end and the widening lower end.
 for poly,c,opacity in [([(-222,-165),(222,-165),(23,0),(-23,0)],'#D9BFD1',.16),([(-23,0),(23,0),(222*u,165),(-222*u,165)],'#9EDACD',.18)]:
  ctx.move_to(*poly[0])
  for pt in poly[1:]:ctx.line_to(*pt)
  ctx.close_path();source(c,opacity);ctx.fill_preserve();source(c,.62);ctx.set_line_width(1.35);ctx.stroke()
 upper=[(-222,-165),(-112,-165),(0,-165),(112,-165),(222,-165)]
 lower=[((j-2)*111*u,165) for j in range(5)]
 # Opposing fans share a narrow gateway spine. Their paths persist through the quarter turn.
 for n in range(5):
  x,y=upper[n];xa,ya=lower[n];z=(n-2)*12
  bez(x,y,x,-101,z,-74,z,0,'#B5A5B2',2.4,.9)
  bez(xa,ya,xa,102,z,76,z,0,'#86BFB3',2.4,.93)
  circle(x,y,9,'#C6AFBB');circle(xa,ya,9,'#8BCDBE')
  circle(z,0,6+2*mid,'#F1BD8E')
 ctx.restore()
 before=1-spin;after=spin
 label(640,171,'Advanced study',21,'#E6DCE2',align='center',a=before)
 label(640,595,'More courses open from the start',22,'#B8DDD3',align='center',a=u*before)
 label(818,385,'Gateways',22,'#F1BD8E',a=mid*before)
 label(388,665,'Open courses',23,'#B8DDD3',align='center',a=after);label(640,665,'Gateways',23,'#F1BD8E',align='center',a=after);label(890,665,'Advanced study',23,'#E6DCE2',align='center',a=after)
cluster_names={
'BEN':['Business &','Entrepreneurship'],'DIS':['Data Science &','Intelligent Systems'],'ENS':['Environment &','Sustainability'],'GOS':['Government','& Society'],'HCB':['Health, Cognition','& Behavior'],'MCC':['Media, Culture','& Communication']}
cluster_colors={'BEN':'#DA7B74','DIS':'#77A3CB','ENS':'#78B2A2','GOS':'#DBB073','HCB':'#B28FC8','MCC':'#A2AF7A','ACC':'#B8ABAD'}
def butterfly(t,s):
 paint(dark);p=E(t,0,.65);label(57,70,'The UCR curriculum',44,wh,1,a=p);label(59,105,'Six clusters',20,'#D2BFCA',a=p)
 x0,y0=239,152;sc=.825;mapend=1160
 q1=E(t,.15,1.2);q2=E(t,s['sentences'][1]-.22,s['sentences'][1]+.65);q3=E(t,s['sentences'][2]-.15,s['sentences'][2]+.65)
 for i,(k,ls) in enumerate(cluster_names.items()):
  yy=y0+(103+i*103.5)*.71;label(48,yy-2,ls[0],17,'#E8DCE4',a=p);label(48,yy+19,ls[1],17,'#E8DCE4',a=p)
  line(48,yy+39,1195,yy+39,'#654A5C',.65,.65*p)
 for z in courses:
  if z['dep']=='ACC':continue
  xx,yy,ww,hh=z['xy'];isgate='GATE' in z['code'];isright=xx>701
  a=q2 if isgate else (q3 if isright else q1);base=cluster_colors[z['dep']]
  if isright:col=mix('#675965','#B9ACB5',a*.66);txtcol='#332332'
  elif isgate:col=mix('#685963','#E6B18A',a);txtcol='#392637'
  else:col=mix('#675965',base,a);txtcol='#322632'
  rx=x0+xx*sc;ry=y0+yy*.71;rw=ww*sc;rh=hh*.71
  # Use the official curriculum map's course positions and gateway spans.
  rect(rx,ry,rw,rh,col,p);label(rx+rw/2,ry+rh/2+2.6,z['code'],7.0,txtcol,align='center',a=p,maxw=rw-3)
 # Dotted separators frame the gateway column rather than all clusters as a single lock.
 for xx in (x0+656*sc,x0+738*sc):
  for yy in range(181,630,11):line(xx,yy,xx,yy+5,'#AE8B9F',1,.32+.36*q2)
 for x,part,meaning,colour,progress in [
     (510,'Left wing','Open courses','#C9E4DE',q1),
     (814,'Spine','Gateways','#F1BD8E',q2),
     (1045,'Right wing','Gateway-dependent courses','#E7DCE3',q3),
 ]:
  label(x,126,part,23,colour,b=True,align='center',a=progress)
  label(x,676,meaning,22,colour,align='center',a=progress)
contour_parts=json.loads((d/'contour.json').read_text())
def trace_curriculum(t,s):
    start=s['cues'][0][0];middle=s['cues'][1][0];right=s['cues'][2][0]
    amounts=[E(t,start,middle-.25),E(t,right,s['cues'][2][1]),E(t,middle,right-.10),E(t,middle,right-.10)]
    for part,amount in zip(contour_parts,amounts):
        if amount<=0:continue
        pts=[]
        for x,y,f in part:
            if f>amount:break
            pts.append((239+.825*x,152+.71*y))
        if len(pts)<2:continue
        for col,width,alpha in [('#311C2B',4,.82),('#F7D5B3',1.85,.98)]:
            source(col,alpha);ctx.set_line_width(width);ctx.move_to(*pts[0])
            for x,y in pts[1:]:ctx.line_to(x,y)
            ctx.stroke()

def outlined_butterfly(t,s):
    butterfly(t,s)
    trace_curriculum(t,s)

def png(path):return C.ImageSurface.create_from_png(str(path))
logo=png(d/'logo.png');qr=png(d/'builder.png'); qr2=png(d/'interests.png')
def image_obj(img,x,y,w,h=None,alpha=1,nearest=False):
 h=h if h is not None else w*img.get_height()/img.get_width()
 ctx.save();ctx.translate(x,y);ctx.scale(w/img.get_width(),h/img.get_height());ctx.set_source_surface(img,0,0)
 if nearest:ctx.get_source().set_filter(C.FILTER_NEAREST)
 ctx.paint_with_alpha(alpha);ctx.restore()
def endcard(t,s):
    paint(paper);p=E(t,0,.55)
    image_obj(logo,1021,36,196,alpha=p)
    label(64,99,'What would you study?',55,plum,1,a=p)
    interest_start=word_start('builder','tell')
    links_start=word_start('builder','links')
    for i,(img,name,url,start,stop) in enumerate([
        (qr,'Try the Program Builder','program.ucr.nl',word_start('builder','try'),interest_start),
        (qr2,'Tell us about your interests','ucr.nl/tell-us-about-your-interests/',interest_start,links_start),
    ]):
        x=338+600*i;w=313
        highlight=E(t,start,start+.38)*(1-E(t,stop-.3,stop))
        label(x,212,name,30,mix(ink,green,highlight),1,align='center',a=p,maxw=560)
        line(x-42*highlight,228,x+42*highlight,228,green,2.5,highlight)
        image_obj(img,x-w/2,248,w,w,alpha=p,nearest=True)
        label(x,617,url,23,green,b=True,align='center',a=p,maxw=536)
    line(640,189,640,644,linec,1,p)
from student_stories import draw_story
def student_story(t,s):
    draw_story(sys.modules[__name__],t,s)

scenes={'question':question,'landscape':land,'field':category,'prescribed':category,'las':category,'reveal':roosevelt,'coverage':coverage,'examples':examples,'pathways':pathways,'how':how,'pyramid':standard,'turn':hourglass,'butterfly':outlined_butterfly,'builder':endcard,
        'start_options':student_story,'graduation':student_story,'keep_interests':student_story,
        'investigate':student_story,'find_focus':student_story,'change_direction':student_story}
def setup():
 global ctx,surf
 surf=C.ImageSurface(C.FORMAT_RGB24,W,H);ctx=C.Context(surf);ctx.scale(SX,SX);ctx.set_line_cap(C.LINE_CAP_ROUND)
def draw(t,s):
 ctx.save();scenes[s['key']](t,s);ctx.restore();surf.flush()
def previews():
 setup()
 for s in timing:
  draw(max(.15,s['end']-s['start']-.65),s)
  surf.write_to_png(str(d/'review'/(s['key']+'.png')))
def render(s):
 setup();key=s['key'];n=round((s['end']-s['start'])*FPS);out=d/'out'/(key+'.mp4')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','3','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(out)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 # Reuse the raster during reading holds. The encoder still receives every 24 fps frame.
 stops={'question':3.45,'landscape':s['cues'][-1][0]+2,'field':3.1,'prescribed':3,'las':s.get('second_sentence',0)+1,'reveal':8,'coverage':s['cues'][-1][0]+1,'history':4.4,'biology':s.get('second_sentence',0)+1,'ppe':5.8,'how':.7,'pyramid':8.4,'turn':s['cues'][-1][0]+2.6,'butterfly':s['sentences'][-1]+1,'gate':s['cues'][-1][0]+1.5,'builder':1}
 if key=='question':stops[key]=s['cues'][1][0]+1.25
 if key in ('pyramid','builder'):stops[key]=s['cues'][-1][1]+.25
 if key=='graduation':stops[key]=word_start('graduation','graduation')+1
 if key=='start_options':stops[key]=0
 if key in ('field','prescribed','las','pathways','coverage','examples','butterfly'):stops[key]=s['end']-s['start']
 for i in range(n):
  t=i/FPS
  if i==0 or t<=stops.get(key,s['end']-s['start'])+1/FPS:draw(t,s)
  proc.stdin.write(surf.get_data())
 proc.stdin.close();assert proc.wait()==0;print(key,n,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='preview':
  (d/'review').mkdir(exist_ok=True)
  previews()
 else:
  (d/'out').mkdir(exist_ok=True)
  from concurrent.futures import ProcessPoolExecutor
  with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(render,[s for s in timing if len(sys.argv)<3 or s['key'] in sys.argv[2:]]))
