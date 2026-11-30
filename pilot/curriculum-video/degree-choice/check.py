from collections import Counter
from pathlib import Path
import io,json,subprocess,sys
from PIL import Image
import zxingcpp

root=Path(__file__).resolve().parent
mp4=Path(sys.argv[1])
data=json.loads((root/'data.json').read_text())
timing=json.loads((root/'timing.json').read_text())
entries=data['dots']
assert len(data['inst'])==18 and len(entries)==454
assert Counter(x['category'] for x in entries.values())=={0:272,1:166,2:12,3:4}
external=[v for k,v in entries.items() if k!='373']
assert Counter(x['status'] for x in external)=={0:315,1:43,2:63,3:15,4:17}
script=(root/'script.json').read_text().lower()
captions=' '.join(
    line for line in (root/'captions.srt').read_text().lower().splitlines()
    if '-->' not in line and not line.strip().isdigit()
)
for unwanted in ['tilburg','semesters','econometrics','739','geography','seven hundred','five of']:
    assert unwanted not in script and unwanted not in captions
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',mp4]))['streams']
v,a,c=streams
assert v['width']==1920 and v['height']==1080 and int(v['nb_frames'])==round(24*timing[-1]['end'])
assert abs(float(a['duration'])-timing[-1]['end'])<.04 and c['codec_name']=='mov_text' and c['disposition']['default']==0
frame=subprocess.check_output(['ffmpeg','-v','error','-ss',str(timing[-1]['end']-3),'-i',mp4,'-frames:v','1','-c:v','png','-f','image2pipe','-'])
im=Image.open(io.BytesIO(frame)).convert('RGB')
for w,h in [(1920,1080),(960,540),(426,240)]:
    codes={x.text for x in zxingcpp.read_barcodes(im.resize((w,h),Image.Resampling.LANCZOS))}
    assert codes=={'https://program.ucr.nl/','https://ucr.nl/tell-us-about-your-interests/'}
subprocess.run(['ffmpeg','-v','error','-xerror','-i',mp4,'-map','0:v','-map','0:a','-f','null','-'],check=True)
print('Verified map totals, original butterfly graphics, narration and captions, frame count, audio, video, both QR codes.',timing[-1]['end'])

# Check slot continuity and the gaps in the encoded picture at each transition.
import numpy as np
plans=json.loads((root/'schedules.json').read_text())['programmes']
grids=[[c['code'] for sem in p['schedule']['semesters'] for c in sem['courses']] for p in plans]
swap_sets=[[i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y] for a,b in zip(grids,grids[1:])]
assert list(map(len,swap_sets))==[10,5,6]
assert all(len(set(b)-set(a))==len(slots) for a,b,slots in zip(grids,grids[1:],swap_sets))
political_codes={'GOSPOLI112','GOSPOLI212','GOSPOLI311','GOSPOLI312','GOSPOLI313'}
politics={i for i in swap_sets[0] if grids[1][i] in political_codes}
philosophy=set(swap_sets[0])-politics
assert len(politics)==len(philosophy)==5 and politics==set(swap_sets[1])
assert all(grids[1][i].startswith('GOSPHIL') or grids[1][i]=='GOSPOLI111' for i in philosophy)
assert {grids[3][i] for i in swap_sets[2]}=={'ENSENVI211','ENSSUST111','GOSGATE102','GOSSOCI215','GOSPOLI312','MCCCOMM212'}
s=next(s for s in timing if s['key']=='pathways')
ppe,phil,env,bridge,add=[c[0] for c in s['cues'][3:]]
closure=next(t for t in s['sentences'] if env < t < s['cues'][5][1])
question=next(t for t in s['sentences'] if bridge < t < s['cues'][6][1])
def colors_at(t):
    buf=subprocess.check_output(['ffmpeg','-v','error','-ss',f"{s['start']+t:.4f}",'-i',str(mp4),
                                 '-frames:v','1','-vf','scale=1280:720','-pix_fmt','rgb24','-f','rawvideo','-'])
    frame=np.frombuffer(buf,dtype=np.uint8).reshape((720,1280,3)).astype(int)
    paper=frame[151,42]
    return [(frame[164+term*73+54,152+row*270+252],paper) for term in range(6) for row in range(4)]
import render as renderer
def blank_for(fields):
    return [i for i,code in enumerate(grids[0]) if renderer.subject(code,0) not in fields]
fields=renderer.legends[0]
assert fields[0]=='Economics and business'
assert len(grids[0])-len(blank_for(fields[:1]))==9
assert all(renderer.subject(k,0)==fields[0] for k in ('BENGATE101','BENBUSI112','BENBUSI312'))
assert renderer.subject('BENGATE102',0)=='Maths & statistics'
for t,gaps in [(2,blank_for(fields[:1])),(s['cues'][1][0]-.3,blank_for(fields[:1])),
               (s['cues'][2][0]-.3,blank_for(fields[:2])),(s['cues'][2][1]-.3,blank_for(fields)),(ppe-.6,[]),(ppe+1.32,swap_sets[0]),(phil-.35,philosophy),(phil+2,[]),
               (env+1.5,swap_sets[1]),(env+3.8,[]),(closure+1,[]),(bridge+.5,[]),(question+.5,[]),(question+2.3,swap_sets[2]),(s['end']-s['start']-.3,[])]:
    observed={i for i,(pix,bg) in enumerate(colors_at(t)) if np.abs(pix-bg).max()<7}
    assert observed==set(gaps),(round(t,2),observed,gaps)
def new_courses(t):
    return {i for i,(pix,_) in enumerate(colors_at(t)) if pix[0]<92 and pix[1]-pix[0]>44}
# Sample the encoded cards on both sides of each spoken cue.
expected_words=[('geographic','ENSENVI211'),('climate','ENSSUST111'),('law','GOSGATE102'),
                ('political','GOSPOLI312'),('sociology','GOSSOCI215'),('communication','MCCCOMM212')]
visible=set()
for word,code in expected_words:
    begin=next(a for token,a,b in renderer.words if token==word and a>=add)
    assert new_courses(begin-.09)==visible,(word,'early')
    visible.add(grids[3].index(code))
    assert new_courses(begin+.29)==visible,(word,'late')

assert new_courses(s['end']-s['start']-.25)==set(swap_sets[2])
print('Verified the ten, five and six replacements, separate politics and philosophy reveals, and six individual courses in the encoded Zeeland sequence.')

# Read the complete labels that the production scene sends to Cairo at the four holds.
renderer.setup()
original=renderer.label
for stage,t in enumerate([ppe-.6,phil+2,env+4,s['end']-s['start']-.3]):
    labels=[[] for _ in range(24)]
    semesters=[]
    def record(x,y,value,*args,**kwargs):
        if value.startswith("Semester "):semesters.append(value)
        for index in range(24):
            sx,sy=renderer.slot_position(index)
            if sx<=x<sx+260 and sy<=y<sy+60 and kwargs.get('a',1)>.99:
                labels[index].append(value)
        original(x,y,value,*args,**kwargs)
    renderer.label=record
    renderer.draw(t,s)
    assert semesters==[f'Semester {term}' for term in range(1,7)]
    assert [' '.join(parts) for parts in labels]==[data['names'][code] for code in grids[stage]]
renderer.label=original

def encoded_pixels(scene,t):
    out=subprocess.check_output(['ffmpeg','-v','error','-ss',f"{scene['start']+t:.6f}",'-i',str(mp4),
                                 '-frames:v','1','-vf','scale=640:360','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(out,np.uint8).reshape((360,640,3)).astype(float)
def scene_pixels(scene,t):
    renderer.draw(t,scene)
    im=Image.frombytes('RGB',(1920,1080),bytes(renderer.surf.get_data()),'raw','BGRX')
    return np.asarray(im.resize((640,360),Image.Resampling.LANCZOS)).astype(float)
byscene={k['key']:k for k in timing}
net=byscene['coverage']; butterfly=byscene['butterfly']
map_scenes=('landscape','field','prescribed','las','reveal','coverage','examples')
assert set(renderer.institution_labels)==set(renderer.inst)
assert len(set(renderer.institution_labels.values()))==18
for key in map_scenes:
    scene=byscene[key]
    t=min(8,scene['end']-scene['start']-.3)
    institutions=[]
    draw_label=renderer.institution_label
    def record_institution(key,*args):
        institutions.append(key)
        draw_label(key,*args)
    renderer.institution_label=record_institution
    try:
        frame=scene_pixels(scene,t)
    finally:
        renderer.institution_label=draw_label
    assert Counter(institutions)==Counter(renderer.inst.keys()),key
    map_region=np.s_[140:344,:350]
    assert np.abs(frame[map_region]-encoded_pixels(scene,t)[map_region]).mean()<4,key
print('Verified all 18 descriptive institution labels across the seven map scenes.')

motion_cues = [
    ('field','economics',1.15,np.s_[167:214,330:395]),
    ('pyramid','earlier',1.05,np.s_[116:286,115:324]),
    ('pyramid','stand',.7,np.s_[111:160,509:541]),
]
for key,word,delay,region in motion_cues:
    scene=byscene[key]
    start=renderer.word_start(key,word)
    before=scene_pixels(scene,start-.42)[region]
    after=scene_pixels(scene,start+delay)[region]
    assert (np.abs(after-before).max(axis=2)>25).sum()>20,(key,word)
    assert np.abs(after-encoded_pixels(scene,start+delay)[region]).mean()<4,(key,word)

# The closing links are highlighted by green underlines. Check those directly
# in the exported frames so differences in scaling the text do not affect the cue check.
def green_pixels(time, center):
    pixels = encoded_pixels(byscene['builder'], time)[112:117,center-17:center+17]
    return np.count_nonzero(pixels[:,:,1] - pixels[:,:,0] > 20)


for word, center in [('try',169), ('tell',469)]:
    start = renderer.word_start('builder', word)
    before = green_pixels(start-.42, center)
    after = green_pixels(start+.6, center)
    assert before < 6 and after > 12, (word, before, after)
print('Verified the timed economics link, prerequisite and independent-study cues, and both closing highlights.')

for scene,times in [(s,[2,6.9,11.2,ppe-.6,phil+2,env+4,s['end']-s['start']-.3]),
                    (net,[3,6.5,9.6]),(byscene['examples'],[3.8,8.6]),
                    (butterfly,[2,7,11.8])]:
    for t in times:
        assert np.abs(scene_pixels(scene,t)-encoded_pixels(scene,t)).mean()<4,(scene['key'],t)
assert [k for k,f in renderer.scenes.items() if f==renderer.outlined_butterfly]==['butterfly']
# The geometry grows during the original narration and becomes visible around all three groups.
diffs=[]
for t in [0,2,7,11.8]:
    with_line=scene_pixels(butterfly,t)
    renderer.scenes['butterfly']=renderer.butterfly
    no_line=scene_pixels(butterfly,t)
    renderer.scenes['butterfly']=renderer.outlined_butterfly
    diffs.append((np.abs(with_line-no_line).max(axis=2)>28).sum())
assert diffs[0]==0 and all(a<b for a,b in zip(diffs,diffs[1:])),diffs
edges=json.loads((root/'network.json').read_text())
assert {e['programme'] for e in edges[0]['links']}=={35,162,281}
assert [node['direction'] for node in edges if any(e['programme']==9 for e in node['links'])]==[
    'Economics & optimisation','Data & predictive modelling','Quantitative economics & finance']
print('Checked 96 full course titles and encoded examples, both network patterns, and the final animated contour.')

assert [q['key'] for q in timing][5:9]==['reveal','coverage','examples','pathways']
assert sum(z['status']<4 for z in external)==436
assert renderer.compared=={int(i) for i,z in entries.items() if i!='373' and z['status']==0}
assert len(renderer.compared)==315
members=[i for group in renderer.bundle_members.values() for i in group]
assert len(members)==len(set(members))==315 and set(members)==renderer.compared
painted=[]
circle=renderer.circle
def capture(x,y,r,col,*args):
    if col==renderer.green:painted.append((x,y))
renderer.circle=capture
renderer.map_dots(9)
renderer.circle=circle
assert len(painted)==315
assert set(painted)=={renderer.net_position(renderer.dots[i]['x'],renderer.dots[i]['y']) for i in renderer.compared}
assert 1.8<ppe-(s['cues'][2][1]+.62)<2.25
assert 1.5<env-s['cues'][4][1]<2.25
assert .6<bridge-s['cues'][5][1]<.7

assert 'geographic information science maps flood risk' in script
assert 'geographic information science maps flood risk' in ' '.join(captions.split())
words=json.loads((root/'words.json').read_text())['pathways']
assert next(a for w,a,_ in words if w=='geographic')==renderer.flood_reveals['ENSENVI211']
# Measure the two label rows at fade-in and at full visibility for every cue.
pairs = [('Left wing', 'Open courses'), ('Spine', 'Gateways'),
         ('Right wing', 'Gateway-dependent courses')]
def labels_and_pixels(scene, t, rows):
    captured = {y: [] for y in rows}
    def record(x,y,value,sz=20,col=renderer.ink,f=0,b=False,align='left',a=1,maxw=None):
        if y in captured:
            renderer.font(sz,f,b)
            width=renderer.ctx.text_extents(value)[4]
            assert align == 'center'
            captured[y].append((value, x, a, x-width/2, x+width/2))
        original(x,y,value,sz,col,f,b,align,a,maxw)
    renderer.label=record
    try:
        pixels=scene_pixels(scene,t)
    finally:
        renderer.label=original
    return captured, pixels

for n,cue in enumerate(butterfly['cues']):
    for t in (cue[0]+.4, cue[0]+1.25):
        boxes, pixels = labels_and_pixels(butterfly, t, (126,676))
        top, bottom = boxes[126], boxes[676]
        assert [(a[0],b[0]) for a,b in zip(top,bottom,strict=True)] == pairs
        assert all(a[1:3]==b[1:3] for a,b in zip(top,bottom))
        assert top[n][2]>0 and all(item[2]==0 for item in top[n+1:])
        if t == cue[0]+1.25:
            assert all(item[2]>.99 for item in top[:n+1])
        for row in (top,bottom):
            assert all(0 < item[3] < item[4] < 1280 for item in row)
            assert all(left[4]+12 < right[3] for left,right in zip(row,row[1:]))
        encoded=encoded_pixels(butterfly,t)
        for band in (slice(50,71),slice(320,346)):
            assert np.abs(pixels[band]-encoded[band]).mean()<5
turn=byscene['turn']
turn_boxes,pixels=labels_and_pixels(turn,5,(595,))
assert turn_boxes[595][0][0]=='More courses open from the start'
assert turn_boxes[595][0][2]>.99
assert np.abs(pixels[282:306]-encoded_pixels(turn,5)[282:306]).mean()<5
print('Verified the new access label and all three aligned pairs against exported frames, including their narration cues.')

overview = byscene['examples']
fourth_word = next(a for w,a,_ in renderer.all_words['examples'] if w=='question')
fourth_text = 'Build around a question or interest'
for t,complete in [(fourth_word-.6, False), (fourth_word+1, True)]:
    calls = []
    edges = []
    edge = renderer.network_edge
    def track_text(x,y,title,*args,**kwargs):
        if kwargs.get('a',1)>.99:
            calls.append((x,y,title))
        original(x,y,title,*args,**kwargs)
    def track_edge(*args,**kwargs):
        edges.append(args)
        edge(*args,**kwargs)
    renderer.label, renderer.network_edge = track_text, track_edge
    try:
        expected = scene_pixels(overview,t)
    finally:
        renderer.label, renderer.network_edge = original, edge
    assert len(edges)==3
    assert 'Four ways to shape a degree at UCR' in [z[2] for z in calls]
    assert ((778,621,fourth_text) in calls)==complete
    region = np.s_[290:322,372:618]
    assert np.abs(expected[region]-encoded_pixels(overview,t)[region]).mean()<4
assert dict(json.loads((root/'script.json').read_text()))['pathways'][6]=='For the fourth option, start with a question. How can Zeeland’s towns and cities adapt to rising seas?'
assert 'start with a question you want to answer' in ' '.join(captions.split())
current_script = dict(json.loads((root/'script.json').read_text()))
for t,title in [(closure+1,plans[2]['label']),(bridge+.5,plans[2]['label']),
                (question+.62,plans[3]['label'])]:
    titles = []
    def record_title(x,y,value,*args,**kwargs):
        if y==116 and kwargs.get('a',1)>.98:
            titles.append(value)
        original(x,y,value,*args,**kwargs)
    renderer.label = record_title
    try:
        expected = scene_pixels(s,t)
    finally:
        renderer.label = original
    assert titles==[title]
    assert np.abs(expected[33:64]-encoded_pixels(s,t)[33:64]).mean()<4
print('Checked four UCR options, three external links, the separately timed fourth reveal, and the updated Zeeland question in the existing course grid.')

coverage_script=current_script['coverage'][0].lower()
assert 'four hundred and thirty six' in coverage_script
assert 'more than three hundred' in coverage_script
speaking = ' '.join(captions.lower().split())
assert 'four hundred and thirty six' in speaking and 'more than three hundred' in speaking
coverage_labels=[]
def record_coverage(x,y,value,*args,**kwargs):
    if x>=900 and kwargs.get('a',1)>.99:
        coverage_labels.append(value)
    original(x,y,value,*args,**kwargs)
renderer.label=record_coverage
try:
    scene_pixels(net,7.5)
finally:
    renderer.label=original
assert coverage_labels==['More than','300','of 436 bachelor’s programmes','and routes reviewed'],coverage_labels
# Check that all four lines make it into the encoded frame. Text is verified
# above, and the visible lines should remain detectable across FFmpeg versions.
coverage_frame = encoded_pixels(net,7.5)
for top,bottom,minimum in [(98,124,100),(128,175,400),(185,200,100),(200,218,65)]:
    region = coverage_frame[top:bottom,454:617]
    ink = np.count_nonzero(region.max(axis=2)<180)
    assert ink > minimum, (top, bottom, ink)
print('Verified that exactly 315 verified comparisons light up, every one of the 436 stays in scope, and the screen, voice and captions agree.')
