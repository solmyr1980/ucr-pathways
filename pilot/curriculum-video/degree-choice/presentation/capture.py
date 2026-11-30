"""Capture editable PowerPoint objects from the approved video renderer."""
from difflib import SequenceMatcher
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import render as video
from cairocffi import Context, ImageSurface, FORMAT_RGB24
import stories

context = Context(ImageSurface(FORMAT_RGB24, 1280, 720))
ctx = video.ctx = context
ops = []
background = ''

def add(*values):
    ops.append(values)

def round_number(n):
    return round(n, 4)

def record_text(x,y,text,sz=20,col=video.ink,f=0,b=False,align='left',a=1,maxw=None):
    if a<=.001 or not text:
        return
    video.font(sz,f,b)
    w = ctx.text_extents(text)[4]
    if maxw and w>maxw:
        sz *= maxw/w
        video.font(sz,f,b)
        w = ctx.text_extents(text)[4]
    left = x-w*{'left':0,'center':.5,'right':1}[align]
    add('text',text,left,y,sz,w,col,f,b,a)

def paint(color):
    global background
    background = color

def record_circle(x,y,r,col,alpha=1,stroke=False,width=1):
    if alpha>.001 and r>0:
        x,y=ctx.user_to_device(x,y)
        add('ellipse',x-r,y-r,2*r,2*r,col,alpha,stroke,width)

def record_rect(x,y,w,h,col,alpha=1):
    if alpha>.001 and w>0 and h>0:
        add('rect',x,y,w,h,col,alpha,False,0)

def record_line(x,y,X,Y,col,width=1,a=1):
    if a>.001 and (x,y)!=(X,Y):
        add('path',((0,x,y),(1,X,Y)),col,a,False,width)

assets = {video.logo:'logo.png', video.qr:'builder.png', video.qr2:'interests.png'}
def record_image(img,x,y,w,h=None,alpha=1,nearest=False):
    if alpha>.001:
        h=h if h is not None else w*img.get_height()/img.get_width()
        add('image',assets[img],x,y,w,h)

def record_path(filled):
    red,green,blue,opacity=ctx.get_source().get_rgba()
    color = '#'+''.join(f'{round(c*255):02x}' for c in (red,green,blue))
    items=[]
    for command,coords in ctx.copy_path():
        points=tuple(v for j in range(0,len(coords),2) for v in ctx.user_to_device(*coords[j:j+2]))
        items.append((command,*points))
    # The preparation highlight uses one long dash to draw its path.
    # These presentation snapshots capture the completed trace.
    if opacity>.001 and any(p[0] in (1,2) for p in items):
        add('path',tuple(items),color,opacity,filled,ctx.get_line_width())

class RecordingContext:
    def __getattr__(self,name):
        return getattr(context,name)

    def stroke(self):
        record_path(False)
        context.new_path()

    def fill_preserve(self):
        record_path(True)

video.ctx = RecordingContext()
ctx = video.ctx
video.paint = paint
video.label = record_text
video.circle = record_circle
video.rect = record_rect
video.line = record_line
video.image_obj = record_image
video.scenes['question'] = video.question

script = dict(json.loads((ROOT/'script.json').read_text()))
scenes = {s['key']:s for s in video.timing}
c=lambda key,idx: scenes[key]['cues'][idx][0]

def finish(key):
    scene = scenes[key]
    return scene['end'] - scene['start'] - .07

def at(key, word, offset=.45):
    return video.word_start(key, word) + offset

def freeze(o):
    if isinstance(o, float):
        return round_number(o)
    if isinstance(o, (tuple, list)):
        return tuple(freeze(v) for v in o)
    return o

def snapshot(key,t,draw=None):
    ops.clear()
    if key=='coverage':
        original_dots,original_examples=video.map_dots,video.example_patterns
        def dots(t):
            original_dots(0)
            if t>1:
                for i in sorted(video.compared):
                    z=video.dots[i]
                    record_circle(*video.net_position(z['x'],z['y']),3.13,video.green)
        video.map_dots=dots
        video.example_patterns=lambda t: original_examples(t) if t>8 else None
    try:
        ctx.save()
        if draw is None:
            video.scenes[key](t,scenes[key])
        else:
            draw(video,t)
        ctx.restore()
        ctx.new_path()
    finally:
        if key=='coverage':
            video.map_dots,video.example_patterns=original_dots,original_examples
    if key=='butterfly':
        # Tiles do not cover one another. Stack the text above the tiles
        # and animate each region together to keep the build responsive.
        region={}
        for course in video.courses:
            x,y,_,_=course['xy']
            region[(round(239+.825*x,4),round(152+.71*y,4))]=(
                1 if 'GATE' in course['code'] else 2 if x>701 else 0)
        tiles=sorted((o for o in ops if o[0]=='rect'),
                     key=lambda o:region[tuple(round(v,4) for v in o[1:3])])
        return [freeze(o) for o in tiles+[o for o in ops if o[0]!='rect']]
    return [freeze(o) for o in ops]

def merge(states):
    """Reuse the same editable objects when a click leaves them in place."""
    slots=[dict(op=op,states=[0]) for op in states[0]]
    previous=slots[:]
    for step, state in enumerate(states[1:],1):
        current=[]
        old=[it['op'] for it in previous]
        for tag,a,b,x,y in SequenceMatcher(None,old,state,autojunk=False).get_opcodes():
            if tag=='equal':
                for item in previous[a:b]:
                    item['states'].append(step)
                    current.append(item)
            elif tag in ('insert','replace'):
                new=[dict(op=op,states=[step]) for op in state[x:y]]
                target=len(slots) if b==len(previous) else next(j for j,item in enumerate(slots) if item is previous[b])
                slots[target:target]=new
                current.extend(new)
        previous=current
    for step,state in enumerate(states):
        assert [item['op'] for item in slots if step in item['states']]==state,step
    return slots

slides=[]
def slide(key,title,stages,narration,*,draw=None,replace=False):
    frames=[snapshot(key,t,draw) for t,_ in stages]
    notes='\n\n'.join(narration)
    assert sum(p.startswith('[Click') for p in narration)==len(stages)-1, title
    if replace:
        # Each click covers the previous drawing in one group. This avoids
        # simultaneous exit and entrance effects on text in the same place.
        objects = []
        for step, frame in enumerate(frames):
            if step:
                frame.insert(0, ('rect',0,0,1280,720,background,1,False,0))
            objects.extend(dict(op=op,states=list(range(step,len(frames)))) for op in frame)
    else:
        objects = merge(frames)
    slides.append(dict(title=title,key=key,background=background,stages=[s for _,s in stages],
                       objects=objects,notes=notes,additive=replace))

slide('question','Which bachelor’s degree should you choose?',
      [(2.3,'Opening question'),(4.,'How much to decide before starting')],
      [script['question'][0],'[Click] '+script['question'][1]])
slide('landscape','A map of Dutch bachelor’s programmes',
      [(5.3,'Universities'),(8.5,'Programme dots and totals')],
      [script['landscape'][0], '[Click] '+script['landscape'][1]])
slide('field','Choose a main field',
      [(4.8,'Main-field programmes'),(7.1,'Economics link')],
      [script['field'][0],'[Click] '+script['field'][1]])
slide('prescribed','Choose a combination',
      [(3.7,'Prescribed combinations'),(5.6,'PPE link')],
      [script['prescribed'][0],'[Click] '+script['prescribed'][1]])
slide('las','Choose the subjects yourself',
      [(5.8,'Liberal Arts and Sciences'),(8,'University College Utrecht'),(13.5,'Three fields')],
      [script['las'][0],'[Click] At University College Utrecht, for example,',
       '[Click] you could combine philosophy, economics and environmental science.'])
slide('reveal','Where does UCR fit on the map?',
      [(.15,'Dutch university map'),(3.3,'University College Roosevelt')],
      ['[Click] '+script['reveal'][0]])
slide('coverage','UCR in the Dutch bachelor landscape',
      [(.03,'Dutch university map'),(4.2,'Reviewed programmes with a related focus'),(9.6,'Examples of connections')],
      ['Of the four hundred and thirty six bachelor’s programmes and routes we reviewed,',
       '[Click] we found more than three hundred with an academic focus you could also pursue at Roosevelt.',
       '[Click to show the ecology and economics examples.]'])
slide('examples','Four ways to shape a degree at UCR',
      [(.85,'University College Roosevelt'),(2.18,'One main field'),(3.8,'A prescribed combination'),
       (5.9,'Your own combination'),(9.,'A question or interest')],
      ['At Roosevelt you can','[Click] focus on one field,','[Click] follow a familiar combination,',
       '[Click] or choose the subjects yourself.','[Click] '+script['examples'][1]])
text=script['pathways']
slide('pathways','Economics and quantitative skills',
      [(3.9,'Economics and business'),(7.5,'Maths and statistics'),(11.6,'Data science and programming'),(14.55,'Full curriculum')],
      [text[0],'[Click] '+text[1],'[Click] '+text[2],'[Click to show the full six-semester plan.]'])
slide('pathways','Philosophy, politics and economics',
      [(16.8,'Space for additional fields'),(18.8,'Politics'),(24.8,'Philosophy and full curriculum')],
      ['Keep some of the maths','[Click] and make room for politics.','[Click] '+text[4]])
slide('pathways','Philosophy, economics and environmental science',
      [(27.6,'Space for environmental science'),(31.0,'Environmental science and full curriculum')],
      ['Keep the philosophy and economics, and swap politics','[Click] for environmental science. You now have a degree built around three subjects you’ve chosen.'])
slide('pathways','How can Zeeland’s towns and cities adapt to rising seas?',
      [(c('pathways',7)-.12,'The question'),
       (video.flood_reveals['ENSENVI211']+.4,'Geographic information science'),
       (video.flood_reveals['ENSSUST111']+.4,'Climate science'),
       (video.flood_reveals['GOSPOLI312']+.4,'Law and political science'),
       (finish('pathways'),'Sociology and communication')],
      [text[6], *('[Click] '+sentence+'.' for sentence in text[7].rstrip('.').split('. '))])
slide('how','How does UCR make room for so many pathways?',[(1.,'Question')],script['how'])
slide('pyramid','One way to structure a degree',
      [(2.6,'Introductory study'),(6.4,'Specialised subjects'),(9.7,'Preparation needed'),(11.3,'Independent study')],
      ['Picture a degree as a pyramid. Introductory courses sit at the base.',
       '[Click] More specialised subjects come later.',
       '[Click] Some of those subjects really do need earlier preparation.',
       '[Click] Others can stand on their own.'])
def draw_turn(R, time):
    # Use the same labels as the map once the schematic has completed its quarter turn.
    turn = finish('turn')
    original = R.label
    def label(x,y,value,*args,**kwargs):
        if time == turn and value == 'Advanced study' and y == 665:
            value = 'Gateway-dependent courses'
        original(x,y,value,*args,**kwargs)
    R.label = label
    try:
        R.hourglass(time,scenes['turn'])
    finally:
        R.label = original

slide('turn','How UCR organises its curriculum',
      [(.6,'Starting arrangement'),(5.3,'Opening courses earlier'),(finish('turn'),'Butterfly arrangement')],
      ['At Roosevelt, we look at what each subject actually needs.',
       '[Click] If a course can stand on its own, we open it up earlier. Sometimes the course itself can teach the background you need.',
       '[Click] '+script['turn'][1]], draw=draw_turn, replace=True)
slide('butterfly','The UCR curriculum',
      [(.7,'Six clusters'),(5.55,'Left wing and open courses'),(8.2,'Spine and gateways'),(11.35,'Right wing and dependent courses')],
      ['[Click] '+script['butterfly'][0],'[Click] '+script['butterfly'][1],'[Click] '+script['butterfly'][2]])
text=script['change_direction']
slide('start_options','Focus',
      [('initial','Focus on sustainable business'),('discovery','A sustainability course')],
      [*script['start_options'],text[0],'[Click] '+text[1]], draw=stories.focus, replace=True)
retained, revised = text[2].split(' and build ',1)
slide('change_direction','Room to change focus',[('vacancies','Open slots')],
      [retained+'.'], draw=stories.focus)
slide('change_direction','Change focus',[('revised','Build the new plan')],
      ['And build '+revised], draw=stories.focus)
text=script['keep_interests']
slide('keep_interests','Combine computing and media',
      [(1.,'Start combining subjects'),(finish('keep_interests'),'Build the combination')],
      [text[0],'[Click] '+text[1]])
slide('investigate','Investigate the Zeeland question',
      list(enumerate(['The Zeeland question','Environmental Studies, Sustainability and Delta Challenges',
                      'Economics, Mathematics and Psychology','Philosophy, Law and Political Science',
                      'Sociology and Communication'])),
      [script['investigate'][0],
       '[Click] Environmental Studies, Sustainability and Delta Challenges help explain flood risk and explore ways to adapt.',
       '[Click] Economics asks who pays. Mathematics and Psychology contribute ways to analyse evidence.',
       '[Click] Philosophy asks what we owe future generations. Law and Political Science ask who decides.',
       '[Click] Sociology and Communication ask which voices are heard.',
       script['investigate'][-1]], draw=stories.investigate, replace=True)
text=script['find_focus']
slide('find_focus','Explore and find a focus',
      list(enumerate(['Try three subjects','Discover a focus in psychology','Build around psychology'])),
      [text[0], *('[Click] '+line for line in text[1:])], draw=stories.explore, replace=True)
text=script['graduation']
slide('graduation','Students who graduate within three years',
      [(at('graduation','build',.7),'Build on what you discover'),
       (finish('graduation'),'Three-year graduation rates')],
      [text[0],'[Click] '+text[1],
       '[Source for the Dutch national figure] https://www.tweedekamer.nl/kamerstukken/detail?did=2025D46190&id=2025Z19669'])
slide('builder','What would you study?',
      [(1.1,'Both links and QR codes'),(2.3,'Program Builder'),(4.0,'Tell us about your interests')],
      [script['builder'][0],'[Click] Try the Program Builder, or',
       '[Click] tell us about your interests. You’ll find both links in the video description.'])
