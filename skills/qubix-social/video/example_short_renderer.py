import atexit,json,os,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30
END=52.3
A=json.load(open('align.json'))
# ---- fonts: looked up by file name, so the same script runs on Linux, macOS and Windows.
# Put Anton and Inter (both free on Google Fonts) in video/fonts/, set QUBIX_FONTS, or install them.
FONT_DIRS=[os.environ.get('QUBIX_FONTS',''),os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts'),
 '/usr/share/fonts',os.path.expanduser('~/.local/share/fonts'),os.path.expanduser('~/Library/Fonts'),'/Library/Fonts',
 os.path.join(os.environ.get('LOCALAPPDATA',''),'Microsoft','Windows','Fonts'),os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts')]
def font(*names):
    want=[n.lower() for n in names]
    for d in FONT_DIRS:
        if not d or not os.path.isdir(d):continue
        for root,_,files in os.walk(d):
            have={f.lower():f for f in files}
            for n in want:
                if n in have:return os.path.join(root,have[n])
    sys.exit(f'font not found: {names[0]}. Put it in video/fonts/ or set QUBIX_FONTS to the folder that has it.')
ANT=font('Anton-Regular.ttf')
INT=font('Inter-Bold.otf','Inter-Bold.ttf','Inter_18pt-Bold.ttf','Inter_24pt-Bold.ttf','Inter_28pt-Bold.ttf')
INTM=font('Inter-Medium.otf','Inter-Medium.ttf','Inter_18pt-Medium.ttf','Inter_24pt-Medium.ttf','Inter_28pt-Medium.ttf')
F=lambda p,s:ImageFont.truetype(p,s)
Y=(255,222,0)
# ---- captions: display word + number of aligned tokens
cap="You can't lose a job that was never posted.|In 2022,=3 Indian IT=2 hired around six lakh freshers.|By 2025?=3|One lakh twenty thousand.|Everyone blames AI.=2|But the staffing firm behind those numbers blames pressure on revenue, costs, and margins.|So is AI=2 innocent?|Not so fast.|Stanford studied payroll data from millions of American workers.|In the jobs most exposed to AI,=2 young people have fallen nineteen percent behind those in other jobs.|Experienced workers?|No such gap.|Stanford calls it a pattern,|not proof.|But companies mostly aren't firing people.|They're just hiring fewer young ones.|No layoffs.|No headlines.|The first job just quietly disappears.|So...|Would you still choose computer science?"
chunks=[];k=0
for sent in cap.split('|'):
    ws=[]
    for tok in sent.split():
        n=1
        if '=' in tok: tok,n=tok.split('=');n=int(n)
        ws.append((tok,A[k][1],A[k+n-1][2]));k+=n
    cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)==3 or sum(len(x[0]) for x in cur)>=15 or w[0][-1] in ',':
            chunks.append(cur);cur=[]
    if cur:
        if len(cur)==1 and chunks and len(ws)>1 and len(chunks[-1])<3 and chunks[-1][-1][0][-1] not in ',' : chunks[-1]+=cur
        else: chunks.append(cur)
assert k==len(A),(k,len(A))
CAPY=1400
_c={}
def rgba(w,h): 
    im=Image.new('RGBA',(w,h),(0,0,0,0));return im,ImageDraw.Draw(im)
def capimg(ci,ai):
    if (ci,ai) in _c:return _c[ci,ai]
    f=F(INT,64);ws=[w[0] for w in chunks[ci]];sp=f.getlength(' ')
    tot=sum(f.getlength(w) for w in ws)+sp*(len(ws)-1)
    if tot>980: f=F(INT,int(64*980/tot));sp=f.getlength(' ');tot=sum(f.getlength(w) for w in ws)+sp*(len(ws)-1)
    sh,sd=rgba(W,150);im,d=rgba(W,150);x=(W-tot)/2
    for i,w in enumerate(ws):
        sd.text((x,35),w,font=f,fill=(0,0,0,255),stroke_width=7,stroke_fill=(0,0,0,255))
        d.text((x,35),w,font=f,fill=Y+(255,) if i==ai else (255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,255));x+=f.getlength(w)+sp
    sh=sh.filter(ImageFilter.GaussianBlur(6));sh.alpha_composite(im);_c[ci,ai]=prep(sh);return _c[ci,ai]
def prep(im):
    a=np.asarray(im).astype(np.float32);al=a[...,3:]/255;return a[...,:3]*al,1-al
def blit(fr,p,x,y,op=1.0):
    rgb,inv=p;h,w=rgb.shape[:2];x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    s=(slice(y0-y,y1-y),slice(x0-x,x1-x));r=fr[y0:y1,x0:x1].astype(np.float32)
    if op>=1:o=rgb[s]+r*inv[s]
    else:o=rgb[s]*op+r*(1-(1-inv[s])*op)
    fr[y0:y1,x0:x1]=o.astype(np.uint8)
def ease(x):x=min(1,max(0,x));return x*x*(3-2*x)
# ---- vignette
yy,xx=np.mgrid[0:H,0:W];r=np.sqrt(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.62))**2)
VIG=np.clip(1.0-0.75*np.clip(r-0.35,0,1),0.2,1)[...,None].astype(np.float32)*0.72
# ---- footage reader: any size or frame rate is filled to 1080x1920 (centre crop) at 30 fps
class Clip:
    def __init__(s,f):
        if not os.path.exists(f):sys.exit(f'missing footage: {f}')
        vf=f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}'
        s.f=f;s.last=None;s.p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=10**8)
    def next(s):
        b=s.p.stdout.read(W*H*3)
        if len(b)==W*H*3:s.last=np.frombuffer(b,np.uint8).reshape(H,W,3)
        elif s.last is None:sys.exit(f'no frames from {s.f}: is it a video ffmpeg can read?')
        return s.last  # past the clip's end, its last frame holds
clips={}
atexit.register(lambda:[c.p.kill() for c in clips.values()])  # stop unread readers quietly, not with broken-pipe errors
def foot(name):
    if name not in clips:clips[name]=Clip(f'f_{name}.mp4')
    return (clips[name].next()*VIG).astype(np.uint8)
# ---- doc cards
CW=1000
BG=np.zeros((H,W,3),np.uint8);g=np.clip(1-np.abs(np.arange(H)-760)/1300,0,1)[:,None,None];BG[:]=(np.array([26,28,34])*g).astype(np.uint8)
class Doc:
    def __init__(s,img,crop,src,hl=(),pad=26):
        im=Image.open(f'shots/{img}.jpg').convert('RGB').crop(crop)
        if pad:
            q=Image.new('RGB',(im.width,im.height+2*pad),(255,255,255));q.paste(im,(0,pad));im=q;crop=(crop[0],crop[1]-pad,crop[2],crop[3]+pad)
        k=CW/im.width;s.k=k;s.crop=crop
        s.im=im.resize((CW,int(im.height*k)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2));s.h=s.im.height
        s.arr=np.asarray(s.im).astype(np.float32);s.hl=hl
        m=Image.new('L',(CW,s.h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,CW-1,s.h-1),22,fill=255);s.mask=m
        tag,d=rgba(W,80);d.rectangle((0,8,10,64),fill=Y+(255,));d.text((28,4),src,font=F(ANT,44),fill=(255,255,255,255));s.tag=prep(tag)
    def frame(s,t,t0,t1):
        a=s.arr.copy()
        for (x,y,w,h,a0,a1) in s.hl:
            p=ease((t-a0)/max(.01,a1-a0)) if t>a0 else 0
            if p<=0:continue
            X=int((x-s.crop[0])*s.k);Yy=int((y-s.crop[1])*s.k);ww=int(w*s.k*p);hh=int(h*s.k)
            a[Yy:Yy+hh,X:X+ww]*=np.array([1,.886,.05],np.float32)
        im=Image.fromarray(a.clip(0,255).astype(np.uint8))
        z=1+0.035*(t-t0)/(t1-t0); e=ease((t-t0)/.28); z*=0.93+0.07*e
        nw,nh=int(CW*z),int(s.h*z);im=im.resize((nw,nh),Image.BILINEAR);m=s.mask.resize((nw,nh),Image.BILINEAR)
        fr=BG.copy();pf=Image.fromarray(fr);cy=760
        pf.paste(im,((W-nw)//2,cy-nh//2),m);fr=np.asarray(pf).copy()
        if e<1:fr=(BG*(1-e)+fr*e).astype(np.uint8)
        blit(fr,s.tag,40,max(48,cy-nh//2-96),e);return fr
TX={}
def big(lines,size=118,w=1000):
    key=(tuple(lines),size)
    if key in TX:return TX[key]
    f=F(ANT,size)
    while max(f.getlength(l[0]) for l in lines)>w: size-=4;f=F(ANT,size)
    lh=int(size*1.28);sh,sd=rgba(W,lh*len(lines)+80);im,d=rgba(W,lh*len(lines)+80)
    for i,(l,c) in enumerate(lines):
        x=(W-f.getlength(l))/2;sd.text((x,20+i*lh),l,font=f,fill=(0,0,0,255),stroke_width=14,stroke_fill=(0,0,0,255));d.text((x,20+i*lh),l,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255))
    sh=sh.filter(ImageFilter.GaussianBlur(14));sh.alpha_composite(im);TX[key]=prep(sh);return TX[key]
WH=(255,255,255)
def put(fr,lines,t,t0,y,size=118):
    e=ease((t-t0)/.16)
    if e>0:blit(fr,big(lines,size),0,int(y+(1-e)*40),e)
src_bt='BUSINESS TODAY  |  21 MARCH 2026';src_st='STANFORD DIGITAL ECONOMY LAB  |  AUG 2026'
d_bth=Doc('bt_head',(0,33,766,318),src_bt,(),0)
d_btn=Doc('bt_num',(8,150,752,664),src_bt,[(22,379,310,48,5.75,7.1),(519,379,196,48,9.05,9.9),(22,437,104,48,9.9,10.6)])
d_btq=Doc('bt_quote',(8,198,752,664),src_bt,[(22,380,520,48,16.1,17.4),(22,438,222,48,17.4,18.0)])
d_sth=Doc('st_head',(0,0,766,540),src_st,(),0)
d_st19=Doc('st_19',(20,28,752,830),src_st,[(252,34,402,50,25.9,26.8),(63,97,425,50,26.8,27.8),(308,159,370,50,28.4,29.1),(297,405,342,50,29.2,30.5),(63,713,594,50,32.1,33.2),(63,775,334,50,33.5,34.2)])
d_stp=Doc('st_pat',(8,150,752,700),src_st,[(230,159,480,50,35.6,36.5),(28,220,352,50,36.6,37.3)])
d_sthi=Doc('st_hire',(20,303,752,553),src_st,[(63,437,636,50,40.4,41.6),(63,498,674,50,38.4,39.9)])
logo=Image.open('logo.png').convert('L')
def logof(z):
    # bright logo on black
    w=int(logo.width*z);h=int(logo.height*z);l=np.asarray(logo.resize((w,h),Image.LANCZOS));l=np.where(l<40,0,l)
    c=np.zeros((H,W),np.uint8);x=(W-w)//2;y=880-h//2
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h);c[y0:y1,x0:x1]=l[y0-y:y1-y,x0-x:x1-x];return np.repeat(c[...,None],3,2)
cp,dd=rgba(700,50);dd.text((2,6),'© Qubix Network. All rights reserved.',font=F(INTM,26),fill=(235,235,235,200));CP=prep(cp)
handle,hd=rgba(W,120);f_=F(ANT,64);hd.text(((W-f_.getlength('@QUBIXNETWORK'))/2,10),'@QUBIXNETWORK',font=f_,fill=Y+(255,));HANDLE=prep(handle)
def base(t):
    if t<2.95:
        fr=foot('office');put(fr,[("YOU CAN'T LOSE A JOB",WH),("THAT WAS NEVER POSTED",Y)],t,0.0,700,124)
        if t<0.5:
            z=2.7-2.0*ease(t/.45);l=logof(z);k=ease((t-.28)/.22);fr=(l*(1-k)+fr*k).astype(np.uint8)
        return fr
    if t<5.0:return d_bth.frame(t,2.95,5.0)
    if t<11.1:return d_btn.frame(t,5.0,11.1)
    if t<13.05:
        fr=foot('code');put(fr,[("EVERYONE",WH),("BLAMES AI",Y)],t,11.2,680,170);return fr
    if t<18.4:return d_btq.frame(t,13.05,18.4)
    if t<21.75:
        fr=foot('typing')
        if t<20.5:put(fr,[("SO IS AI",WH),("INNOCENT?",Y)],t,18.45,680,170)
        else:put(fr,[("NOT SO FAST",Y)],t,20.55,760,190)
        return fr
    if t<25.75:return d_sth.frame(t,21.75,25.75)
    if t<34.6:return d_st19.frame(t,25.75,34.6)
    if t<37.6:return d_stp.frame(t,34.6,37.6)
    if t<42.35:return d_sthi.frame(t,37.6,42.35)
    if t<44.55:
        fr=foot('sky');put(fr,[("NO LAYOFFS",WH)],t,42.4,640,170);put(fr,[("NO HEADLINES",Y)],t,43.45,860,170);return fr
    if t<47.5:
        fr=foot('man');put(fr,[("THE FIRST JOB",WH),("JUST DISAPPEARS",Y)],t,44.7,680,150);return fr
    if t<51.05:
        fr=foot('young');put(fr,[("WOULD YOU STILL CHOOSE",WH),("COMPUTER SCIENCE?",Y)],t,48.5,700,130);return fr
    z=2.7-2.0*ease((t-51.05)/.55);fr=logof(z);blit(fr,HANDLE,0,1250,ease((t-51.5)/.3));return fr
def frame(t):
    fr=base(t)
    if not fr.flags.writeable:fr=fr.copy()
    if t<51.0:
        for ci,c in enumerate(chunks):
            nx=chunks[ci+1][0][1] if ci+1<len(chunks) else 51.0
            if c[0][1]<=t<min(nx,c[-1][2]+.45):
                ai=max([i for i,w in enumerate(c) if w[1]<=t+.02] or [0]);blit(fr,capimg(ci,ai),0,CAPY);break
    fr[:14]=(30,30,30);fr[:14,:int(W*min(1,t/END))]=Y
    blit(fr,CP,36,1850);return fr
if __name__=='__main__':
    # python example_short_renderer.py test 3.0 10.5  -> preview frames t_03.00.jpg, t_10.50.jpg
    # python example_short_renderer.py                -> video.tmp.mp4 (no sound; mix.py adds voice and music)
    if len(sys.argv)>1 and sys.argv[1]=='test':
        for t in map(float,sys.argv[2:]):Image.fromarray(frame(t)).resize((360,640),Image.LANCZOS).save(f't_{t:05.2f}.jpg',quality=90)
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','video.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(int(END*FPS)):p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close();sys.exit(p.wait())
