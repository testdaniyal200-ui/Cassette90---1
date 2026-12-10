"""Original procedural artwork; no pixels sampled from the reference. Requires Pillow and NumPy.
Coordinates use 1536 x 1024 logical units; all masters use 2x resolution.
System font paths can be overridden with environment variables; fonts are not redistributed.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math, random, os, json, hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]; S=2; W,H=1536,1024
rng=np.random.default_rng(90); rr=random.Random(90)
A=R/'Artwork'; B=R/'Assets'; A.mkdir(exist_ok=True); B.mkdir(exist_ok=True)
def blank(w=W,h=H): return Image.new('RGBA',(w*S,h*S))
def xy(q):return tuple(round(i*S) for i in q)
def rect(d,q,fill,rad=0,outline=None,width=1):d.rounded_rectangle(xy(q),radius=rad*S,fill=fill,outline=outline,width=width*S)
def ellipse(d,q,fill,outline=None,width=1):d.ellipse(xy(q),fill=fill,outline=outline,width=width*S)
def line(d,q,fill,width=1):d.line([xy(p) for p in q],fill=fill,width=max(1,round(width*S)))
def poly(d,q,fill):d.polygon([xy(p) for p in q],fill=fill)
def save(im,name,where=A):im.save(where/(name+'.png'),compress_level=5)
def noise(w,h,base,amp=12,style='paper'):
    w*=S;h*=S
    v=rng.normal(0,amp,(h,w)).astype(np.float32)
    for scale,strength in [(5,amp*.6),(26,amp*.55),(110,amp*.5)]:
        p=rng.integers(0,256,(max(2,h//scale),max(2,w//scale)),dtype=np.uint8)
        n=np.asarray(Image.fromarray(p).resize((w,h),Image.Resampling.BICUBIC),dtype=np.float32)
        v+=(n-128)*strength/85
    if style=='plastic':
        yy,xx=np.ogrid[:h,:w]; v+=3*np.sin(xx*2.7)+3*np.sin(yy*2.5)
    arr=np.clip(np.array(base,dtype=np.float32)[None,None,:]+v[:,:,None],0,255).astype(np.uint8)
    return Image.fromarray(arr,'RGB').convert('RGBA')
def maskshape(im,shape):
    m=Image.new('L',im.size);shape(ImageDraw.Draw(m));im.putalpha(m);return im
def roughen(im,amount=9):
    ar=np.array(im); n=rng.normal(0,amount,ar.shape[:2]); ar[:,:,:3]=np.clip(ar[:,:,:3].astype(float)+n[:,:,None],0,255).astype('uint8');return Image.fromarray(ar)
def font(env,default,size):return ImageFont.truetype(os.getenv(env,default),int(size*S))
BOLD='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; REG='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'; COND='/usr/share/fonts/truetype/open-sans/OpenSans-CondBold.ttf'; SCRIPT='/usr/share/fonts/opentype/lobstertwo/LobsterTwo-Italic.otf'
def txt(d,p,t,size,fill=(38,31,25,255),f=BOLD,anchor='lt'):d.text(xy(p),t,font=font('CASSETTE_'+('SCRIPT' if f==SCRIPT else 'COND' if f==COND else 'REG' if f==REG else 'BOLD'),f,size),fill=fill,anchor=anchor)
def fitted(im,t,q,f,fill):
    ff=font('CASSETTE_SCRIPT' if f==SCRIPT else 'CASSETTE_COND',f,180); bb=ff.getbbox(t); temp=Image.new('RGBA',(bb[2]-bb[0]+4,bb[3]-bb[1]+4));ImageDraw.Draw(temp).text((2-bb[0],2-bb[1]),t,font=ff,fill=fill);temp=temp.resize(xy((q[2]-q[0],q[3]-q[1])),Image.Resampling.LANCZOS);im.alpha_composite(temp,xy(q[:2]))
def wear(im,num,light=(206,169,121),dark=(72,49,32),alpha=100,box=(0,0,W,H)):
    d=ImageDraw.Draw(im);x0,y0,x1,y1=box
    for _ in range(num):
        x=rr.uniform(x0,x1); y=rr.uniform(y0,y1); r=rr.random()**3*3+.12; c=light if rr.random()>.4 else dark;ellipse(d,(x,y,x+r,y+r*.65),(*c,rr.randint(15,alpha)))
# Base shell
shell=blank();d=ImageDraw.Draw(shell);rect(d,(3,6,1533,1014),(23,19,17),51, (109,81,59),3);rect(d,(12,15,1524,1006),(65,50,42),45,(14,12,10),4);rect(d,(22,26,1514,998),(44,35,30),40,(125,99,75),2)
tex=noise(1492,971,(52,42,36),12,'plastic');maskshape(tex,lambda d:d.rounded_rectangle(xy((0,0,1492,971)),radius=38*S,fill=255));shell.alpha_composite(tex,xy((22,26)));d=ImageDraw.Draw(shell);rect(d,(22,26,1514,998),None,40,(122,99,76,170),2);rect(d,(29,34,1507,988),None,36,(17,14,12,200),2)
save(shell,'01_shell');
# Lower molded cassette geometry
mold=blank();d=ImageDraw.Draw(mold);p=[(273,797),(1263,797),(1310,970),(1294,989),(247,989),(227,970)];poly(d,[(x,y+8) for x,y in p],(13,10,9,180));poly(d,p,(112,85,62,255));p2=[(282,808),(1253,808),(1298,968),(1285,980),(256,980),(239,968)];t=noise(W,H,(57,46,39),12,'plastic');maskshape(t,lambda d:d.polygon([xy(i) for i in p2],fill=255));mold.alpha_composite(t);d=ImageDraw.Draw(mold);line(d,[(280,811),(1252,811),(1295,968)],(151,115,81,160),2);line(d,[(250,977),(1285,977)],(20,16,12),3)
for q,r in [((351,896,435,980),42),((509,886,568,944),16),((704,870,833,931),12),((965,886,1024,944),16),((1102,896,1186,980),42)]:
    rect(d,q,(124,97,74),r);x,y,x2,y2=q;rect(d,(x+3,y+3,x2-3,y2-3),(17,13,11),r-2);rect(d,(x+6,y+6,x2-6,y2-6),(31,23,18),r-4)
save(mold,'02_molded_base')
# Paper label with torn perimeter
paper=blank();d=ImageDraw.Draw(paper);rect(d,(38,71,1501,791),(16,12,9,200),24);pts=[(82,76),(145,73),(380,75),(650,72),(932,75),(1230,76),(1418,76),(1454,95),(1489,124),(1497,150),(1493,294),(1496,449),(1492,612),(1495,750),(1480,776),(1450,784),(1250,783),(970,787),(720,781),(455,784),(190,781),(73,783),(48,765),(43,741),(46,521),(43,317),(48,151),(69,123),(81,100)];
t=noise(W,H,(222,194,151),8,'paper'); maskshape(t,lambda d:d.polygon([xy(p) for p in pts],fill=255));paper.alpha_composite(t);d=ImageDraw.Draw(paper);line(d,pts+[pts[0]],(244,221,177,200),2);line(d,[(47,267),(376,269),(772,267),(1132,269),(1492,267)],(114,76,39,120),2);line(d,[(49,270),(1491,270)],(250,229,191,160),2);poly(d,[(1421,77),(1490,126),(1496,153),(1464,140),(1443,109)],(166,125,79,255));poly(d,[(1421,77),(1444,112),(1467,132),(1487,133)],(247,220,171,255));stain=blank(); sd=ImageDraw.Draw(stain);poly(sd,[(44,659),(96,678),(238,748),(226,781),(53,780)],(193,149,82,90));paper.alpha_composite(stain);save(paper,'03_paper_label')
stripes=blank();d=ImageDraw.Draw(stripes);rect(d,(45,374,1493,429),(194,83,56),0);rect(d,(45,451,1493,512),(55,123,122),0);stripes=roughen(stripes,6);save(stripes,'04_printed_stripes')
# Dust / fibers / physical edge marks on separate layer
patina=blank();d=ImageDraw.Draw(patina);wear(patina,32000,alpha=125,box=(45,78,1493,780));wear(patina,18000,alpha=130,box=(22,799,1514,997));wear(patina,5000,alpha=100,box=(28,25,1500,70));
for _ in range(650):
    x=rr.uniform(45,1490);y=rr.uniform(77,780);l=rr.uniform(1,12);line(d,[(x,y),(x+l,y+rr.uniform(-3,3))],(108,70,37,rr.randint(8,40)),.35)
for _ in range(95):
    x=rr.uniform(30,1500);y=rr.choice([rr.uniform(25,65),rr.uniform(799,991)]);line(d,[(x,y),(x+rr.uniform(3,30),y+rr.uniform(-4,4))],(179,136,90,rr.randint(30,120)),.65)
save(patina,'05_patina')
# Screw heads
screws=blank();d=ImageDraw.Draw(screws)
for x,y in [(59,63),(1480,63),(59,947),(1480,947)]:
    ellipse(d,(x-33,y-32,x+33,y+36),(12,10,8));ellipse(d,(x-30,y-30,x+30,y+30),(105,84,66),(176,145,111),2);ellipse(d,(x-23,y-23,x+23,y+23),(145,116,88),(32,24,17),2);ellipse(d,(x-19,y-19,x+19,y+19),(91,71,54));poly(d,[(x-5,y-19),(x+6,y-19),(x+6,y-6),(x+18,y-6),(x+18,y+5),(x+5,y+5),(x+5,y+18),(x-6,y+18),(x-6,y+5),(x-18,y+5),(x-18,y-6),(x-5,y-6)],(25,19,15));line(d,[(x-17,y+6),(x-6,y+6),(x-6,y+17)],(212,173,124),1)
save(roughen(screws,6),'06_screws')
# Typography
ink=blank();d=ImageDraw.Draw(ink);c=(38,32,26,255); red=(174,65,41,255)
for x in [125,143,161]:poly(d,[(x,145),(x+14,145),(x-5,184),(x-19,184)],red)
fitted(ink,'D.A PRODUCTION',(182,145,434,185),COND,c);line(d,[(471,114),(471,215)],c,2);line(d,[(1203,114),(1203,215)],c,2);fitted(ink,'Cassette 90',(505,103,1129,252),SCRIPT,c);line(d,[(575,269),(680,247),(804,232),(975,221)],red,8);line(d,[(1016,222),(1131,228)],red,4)
for i,t in enumerate(['C A S S E T T E','T A P E','E M U L A T I O N']):txt(d,(1254,126+i*29),t,20,c,REG)
for x,t in [(247,'WARMTH'),(1291,'MIX')]:txt(d,(x,577),t,35,c,anchor='mt')
txt(d,(352,650),'WEAR',41,c);fitted(ink,'Mixtape',(1212,642,1468,729),SCRIPT,(43,67,103,255));line(d,[(1264,752),(1451,695)],(43,67,103,255),2)
# ink distress removes tiny speckles, revealing underlying material, not borrowed texture
ar=np.array(ink); holes=rng.random(ar.shape[:2])<.025;ar[:,:,3][holes]=ar[:,:,3][holes]//3;ink=Image.fromarray(ar);save(ink,'07_typography')
# Fixed dial ticks
sc=blank();d=ImageDraw.Draw(sc)
for cx in [247,1291]:
    cy=438
    for i in range(13):
        a=math.radians(135+i*22.5);r1=117 if i%2==0 else 126;r2=138 if i%2==0 else 133;line(d,[(cx+math.cos(a)*r1,cy+math.sin(a)*r1),(cx+math.cos(a)*r2,cy+math.sin(a)*r2)],c,3 if i%2==0 else 1.6)
for x,y,t in [(137,539,'0'),(356,539,'10'),(1178,539,'DRY'),(1404,539,'WET'),(527,723,'0'),(1114,723,'10')]:txt(d,(x,y),t,25,c,anchor='mt')
for i in range(9):x=527+(1114-527)*i/8;line(d,[(x,696),(x,714 if i in (0,8) else 720)],c,2)
save(sc,'08_scales')
# Window frame and interior
window=blank();d=ImageDraw.Draw(window);rect(d,(421,306,1121,588),(255,230,191),45);rect(d,(426,311,1116,584),(34,27,22),43,(91,70,51),4);rect(d,(440,325,1103,570),(118,87,59),35,(12,10,8),3);rect(d,(448,333,1095,562),(35,27,23),28);inside=noise(647,229,(42,33,27),5);maskshape(inside,lambda d:d.rounded_rectangle(xy((0,0,647,229)),radius=27*S,fill=255));window.alpha_composite(inside,xy((448,333)));d=ImageDraw.Draw(window);rect(d,(500,413,1040,480),(53,40,30),5);line(d,[(500,429),(1040,429)],(133,105,82),2);line(d,[(450,548),(1090,548)],(113,81,52),2);save(window,'09_window')
# Tape masses, fixed, circular grooves
reelsback=blank();d=ImageDraw.Draw(reelsback)
for x in [558,979]:
    for r in range(144,70,-1):
        v=34+int(9*math.sin(r*.7))+rr.randint(0,8);ellipse(d,(x-r,449-r,x+r,449+r),(v+9,v,v-6), (v+12,v+3,v-3),1)
# clip to window opening
mask=Image.new('L',reelsback.size);ImageDraw.Draw(mask).rounded_rectangle(xy((450,336,1093,561)),radius=26*S,fill=255);ar=np.array(reelsback);ar[:,:,3]=np.minimum(ar[:,:,3],np.array(mask));reelsback=Image.fromarray(ar);save(reelsback,'10_tape_packs')
# Fixed slider track
track=blank();d=ImageDraw.Draw(track);rect(d,(506,643,1127,690),(246,221,178),25);rect(d,(510,647,1124,686),(92,65,43),21);rect(d,(514,651,1120,682),(23,17,13),17);line(d,[(535,679),(1103,679)],(125,94,63),2);save(track,'11_slider_track')
# Knob shadow, body and pointer separated, 256 logical square
knobshadow=blank(280,280);d=ImageDraw.Draw(knobshadow);ellipse(d,(27,36,254,265),(10,6,3,200));knobshadow=knobshadow.filter(ImageFilter.GaussianBlur(10*S));save(knobshadow,'knob_shadow',B)
knob=blank(256,256);d=ImageDraw.Draw(knob);ellipse(d,(16,16,240,240),(46,31,19),(28,19,13),2);ellipse(d,(20,20,236,236),(148,110,66),(216,182,128),2)
for i in range(60):
    a=2*math.pi*i/60; b=a+.035; r0=101;r1=109;poly(d,[(128+math.cos(a)*r0,128+math.sin(a)*r0),(128+math.cos(a)*r1,128+math.sin(a)*r1),(128+math.cos(b)*r1,128+math.sin(b)*r1),(128+math.cos(b)*r0,128+math.sin(b)*r0)],(89,61,36) if math.sin(a)>.1 else (235,206,153))
# Diffuse light on the cylindrical side wall and chamfer.
ka=np.array(knob); yy,xx=np.ogrid[:512,:512]; dx=(xx-256)/2;dy=(yy-256)/2;rad=np.sqrt(dx*dx+dy*dy); edge=(rad>96)&(rad<113)&(ka[:,:,3]>0); shade=np.clip(1.0-.28*(dy/112)-.10*(dx/112),.64,1.3);ka[:,:,:3][edge]=np.clip(ka[:,:,:3][edge]*shade[edge,None],0,255).astype('uint8');knob=Image.fromarray(ka);d=ImageDraw.Draw(knob)
ellipse(d,(27,26,229,228),(211,180,132),(248,224,182),3)
t=noise(192,192,(219,190,143),5);maskshape(t,lambda d:d.ellipse(xy((0,0,192,192)),fill=255)); aa=np.array(t); y,x=np.ogrid[:384,:384]; r=np.sqrt(((x-192)/192)**2+((y-192)/192)**2); lighting=8-12*(y-192)/192-5*(x-192)/192-8*np.maximum(0,(r-.82)/.18);aa[:,:,:3]=np.clip(aa[:,:,:3].astype(float)+lighting[:,:,None],0,255).astype('uint8');t=Image.fromarray(aa);knob.alpha_composite(t,xy((32,30)));d=ImageDraw.Draw(knob);d.arc(xy((26,25,230,229)),190,330,fill=(255,238,202),width=3*S);d.arc(xy((24,23,232,231)),0,175,fill=(101,73,43),width=2*S);save(knob,'knob_body',B)
ptr=blank(256,256);d=ImageDraw.Draw(ptr);rect(d,(123,34,133,109),(34,27,22),2,(106,85,61),1);line(d,[(124,37),(124,105)],(182,149,103),1);save(ptr,'knob_pointer',B)
# Reel with independent alpha holes and circular pivot
reel=blank(208,208);d=ImageDraw.Draw(reel);ellipse(d,(3,3,205,205),(139,103,65),(90,63,42),2);ellipse(d,(7,7,201,201),(212,181,137),(242,218,180),2);ellipse(d,(19,19,189,189),(174,137,93),(240,213,167),3);ellipse(d,(30,30,178,178),(210,177,128),(121,87,50),2);ellipse(d,(41,41,167,167),(0,0,0,0));
for i in range(6):
    a=i*math.pi/3; pts=[]
    for r,b in [(61,-.14),(77,-.14),(77,.14),(61,.14),(48,.14),(48,-.14)]:pts.append((104+r*math.cos(a+b),104+r*math.sin(a+b)))
    poly(d,pts,(216,186,138));
for i in range(12):
    a=i*math.pi/6;line(d,[(104+83*math.cos(a),104+83*math.sin(a)),(104+95*math.cos(a),104+95*math.sin(a))],(144,107,69),3)
# directional shading adds depth to the ivory spokes and recessed hub.
ra=np.array(reel); yy,xx=np.ogrid[:416,:416]; rad=np.sqrt(((xx-208)/208)**2+((yy-208)/208)**2); light=10-17*(yy-208)/208-8*(xx-208)/208-8*np.maximum(0,(rad-.83)/.17);ra[:,:,:3]=np.clip(ra[:,:,:3].astype(float)+light[:,:,None],0,255).astype('uint8');reel=Image.fromarray(ra);save(roughen(reel,5),'reel',B)
# Glass overlay, separate from reels
G=blank(690,274);d=ImageDraw.Draw(G);rect(d,(16,17,674,257),(128,95,67,24),31);line(d,[(39,35),(647,35)],(233,203,159,40),2);line(d,[(41,245),(652,245)],(237,199,147,90),1);line(d,[(28,40),(28,231)],(248,209,161,70),1)
for _ in range(180):
    x=rr.uniform(27,650);y=rr.uniform(28,245);line(d,[(x,y),(x+rr.uniform(-12,23),y+rr.uniform(-6,7))],(224,195,153,rr.randint(5,55)),.5)
reflection=blank(690,274);ar=np.zeros((548,1380,4),dtype=np.uint8); yy,xx=np.ogrid[:548,:1380]; sheen=26*np.exp(-((yy-112)/27)**2)*np.exp(-((xx-690)/600)**6)+12*np.exp(-((yy-237)/13)**2); ar[:,:,:3]=[238,211,172];ar[:,:,3]=sheen.astype('uint8');G.alpha_composite(Image.fromarray(ar));save(G,'glass',B)
# Slider thumb and its shadow
sh=blank(126,112);d=ImageDraw.Draw(sh);rect(d,(14,15,113,97),(23,13,6,185),18);sh=sh.filter(ImageFilter.GaussianBlur(8*S));save(sh,'thumb_shadow',B)
th=blank(96,84);d=ImageDraw.Draw(th);rect(d,(3,6,93,81),(105,72,37),14);rect(d,(3,2,93,74),(211,173,120),13,(244,219,177),2);rect(d,(10,8,86,67),(223,188,140),9,(177,135,83),1)
for i in range(6):x=20+i*11;rect(d,(x,12,x+5,61),(153,111,66),2);line(d,[(x+6,13),(x+6,60)],(247,217,169),2)
save(roughen(th,5),'thumb',B)
# Assemble fixed assets, preserving originals. Runtime uses fixed panel + separate controls.
base=blank();
for p in sorted(A.glob('[0-9][0-9]_*.png')):base.alpha_composite(Image.open(p).convert('RGBA'))
save(base,'panel',B)
# Preview uses same placements, rotation and z order as JUCE editor.
preview=base.copy()
def place(name,x,y,angle=None):
    im=Image.open(B/(name+'.png')).convert('RGBA');
    if angle is not None: im=im.rotate(-angle,Image.Resampling.BICUBIC,expand=False)
    preview.alpha_composite(im,xy((x,y)))
for cx in [558,979]:place('reel',cx-104,345)
place('glass',426,311)
for cx,val in [(247,.35),(1291,.70)]:
    place('knob_shadow',cx-140,438-140);place('knob_body',cx-128,438-128);place('knob_pointer',cx-128,438-128,-135+270*val)
x=527+(1114-527)*.25;place('thumb_shadow',x-63,666-56);place('thumb',x-48,666-42)
preview.convert('RGB').save(R/'Documentation'/'Assembled_Preview.jpg',quality=95,subsampling=0)
layout={'logical_size':[W,H],'raster_scale':2,'knobs':{'warmth':[247,438],'mix':[1291,438],'body_size':[256,256],'shadow_size':[280,280],'rotation_degrees':[-135,135]},'wear':{'center_y':666,'travel_x':[527,1114],'thumb_size':[96,84]},'reels':{'centers':[[558,449],[979,449]],'size':[208,208]},'glass_bounds':[426,311,690,274],'layer_order':['panel','reel','glass','knob_shadow','knob_body','knob_pointer','thumb_shadow','thumb'],'preview_defaults':{'wear':.25,'warmth':.35,'mix':.70}}
(R/'Documentation'/'layout.json').write_text(json.dumps(layout,indent=2));
manifest=[]
for p in sorted(list(A.glob('*.png'))+list(B.glob('*.png'))):
    manifest.append({'path':str(p.relative_to(R)),'dimensions':list(Image.open(p).size),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'Documentation'/'asset_manifest.json').write_text(json.dumps(manifest,indent=2))
