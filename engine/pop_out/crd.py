import sys,math,json,subprocess,cv2,numpy as np,functools
import render as R
from render import over,pose,pil,lines,seg,eio,eo,back,mixf,head,body,Image,ImageDraw,ImageFilter
W,H,FPS=1080,1920,30; wh=(255,255,255); AM=(255,200,40); INK=(18,22,30); MD=sys.argv[1]; SITE=len(sys.argv)>1 and 'tt' in sys.argv
RT=dict(direction='rtl',language='he'); A_='/home/claude/voice-studio/audio/'
dur=lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',A_+f+'.mp3']))
def label(t,f,c,bg=None,px=34,py=18):
    d=ImageDraw.Draw(Image.new('L',(9,9))); w=int(d.textlength(t,font=f,**RT)); h=int(f.size*1.15); im=Image.new('RGBA',(w+2*px,h+2*py),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle([0,0,im.width-1,im.height-1],min(im.height//2,34),fill=bg)
    d.text((im.width/2,im.height/2),t,font=f,fill=c,anchor='mm',**RT); return pil(im)
def put(img,s,cx,cy,k=1,op=1):
    if op>0 and k>.01: over(img,s,pose(s,cx,cy,k),op)
# כיתובי ספק באנגלית: אזור לניקוי לכל טווח פריימים (x0,y0,x1,y1)
CLEAN=[((0,109),(250,530,1010,605)),((414,466),(640,600,1180,655)),((664,701),(100,600,760,660)),((745,850),(150,290,690,460))]
@functools.lru_cache(400)
def fr(i):
    a=cv2.imread(f'crd/f{i:04d}.jpg')
    for (p,q),(x0,y0,x1,y1) in CLEAN:
        if p<=i<=q:
            r=a[y0:y1,x0:x1]; mn=r.min(2).astype(int); bl=cv2.GaussianBlur(r,(0,0),14).min(2).astype(int); m=((mn>bl+14)&(mn>95)).astype(np.uint8); m=cv2.dilate(m,np.ones((7,7))); a[y0:y1,x0:x1]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
    return a
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); YY,XX=np.mgrid[0:720,0:1280].astype(np.float32)
@functools.lru_cache(4)
def flow(i):
    g=[cv2.cvtColor(fr(k),cv2.COLOR_BGR2GRAY) for k in(i,i+1)]; return DIS.calc(g[0],g[1],None),DIS.calc(g[1],g[0],None)
def at(f):
    i=int(f); u=f-i
    if u<.02: return fr(i)
    a,b=flow(i); p=cv2.remap(fr(i),XX-u*a[...,0],YY-u*a[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=cv2.remap(fr(i+1),XX-(1-u)*b[...,0],YY-(1-u)*b[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(p,1-u,q,u,0)
V=['reel-photo-hot-reader-%d'%k for k in range(1,6)]+['reel-bike-hot-follow']
if SITE: V[4]='reel-bike-hot-site'
O='crd_tt' if SITE else 'crd'; D=[dur(v) for v in V]
T=[.05]; 
for k,g in enumerate((-.25,-.05,.0,.05,.12)): T.append(T[-1]+D[k]+g)
TOT=T[5]+D[5]+.45
# צילומים: התחלה, פריים ראשון, אחרון, מרכז x התחלה/סוף, גובה חיתוך התחלה/סוף, מרכז y
S=[(0,34,62,480,505,528,500,264,262),(1.95,287,292.4,572,572,700,650,350,340),(4.12,704,744,612,600,560,480,425,435),(T[1],388,412,655,655,720,660,365,385),(T[1]+2.35,266,284,680,665,640,570,400,435),(T[2],446,465,520,500,720,680,360,380),(T[2]+1.15,467,475,640,640,720,690,360,360),(T[2]+2.0,415,437,655,665,700,660,350,345),(T[3],600,661,645,645,720,680,360,370),(T[3]+2.55,664,699,655,650,600,520,420,460),(T[4],754,845,880,880,0,0,0,0)]
gy=np.linspace(0,1,H,dtype=np.float32)[:,None]; GR=(1-.80*np.clip((gy-.58)/.30,0,1)**1.1)*(1-.28*np.clip((.14-gy)/.14,0,1)); GR=GR[...,None]
def cap(a,b=None,s=92): return lines([(a,head(s),wh)]+([(b,head(s),AM)] if b else []),gap=int(s*1.16),h=460)
TX=[(0.1,1.92,cap('מהמצלמה למחשב,')),(1.98,4.05,cap('ומשם בוואטסאפ','לעצמכם?')),(4.2,T[1]-.05,cap('יש דרך','קצרה יותר',118)),(T[1]+.1,T[1]+2.3,cap('מכניסים','את כרטיס המצלמה')),(T[1]+2.4,T[2]-.05,cap('מחברים','ישר לטלפון')),(T[2]+.05,T[2]+1.95,cap('התמונות עוברות','בקובץ המקורי')),(T[2]+2.02,T[3]-.05,cap('בלי מחשב','באמצע')),(T[3]+.1,T[3]+2.5,cap('כ-2,000','כבר נמכרו',110)),(T[3]+2.6,T[4]-.05,cap('98.9%','דירוג חיובי',110))]
USB=label('חיבור USB-C',body(44),wh,(0,0,0,150),30,14); AI=label('קריינות: קול AI',body(28),(225,230,235),(0,0,0,110),20,8)
C1=cap('רוצים אחד כזה?' if SITE else 'רוצים את הקישור?',None,84); C2=label('כתבו בתגובה',body(60),wh); C3=label('יגואר',head(150),INK,AM+(255,),70,20); E1=lines([('אהבתם?',head(108),wh),('תעקבו אחרינו',head(88),AM),('לעוד תוכן מעניין',head(88),AM)],h=460,gap=118); U1=label('הכתובת להקלדה',body(60),wh); U2=label('myripo.com/photo-store',body(66),INK,AM+(255,),44,22)
def sharp(a): b=cv2.GaussianBlur(a,(0,0),2.4); return cv2.addWeighted(a,1.55,b,-.55,0)
def scene(t):
    k=max(i for i,s in enumerate(S) if s[0]<=t+1e-6); s=S[k]; te=S[k+1][0] if k+1<len(S) else TOT; u=(t-s[0])/(te-s[0]); f=mixf(s[1],s[2],min(u,1)); src=at(f); punch=.05*math.exp(-(t-s[0])*9)
    if k==len(S)-1:
        z=1.92*(1+.05*u+punch); M=np.float32([[z,0,540-z*892],[0,z,640-z*385]]); img=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b=cv2.resize(cv2.GaussianBlur(cv2.resize(img,(135,240)),(0,0),12),(W,H)); y1=int(640+z*(718-385))-70; m=np.clip((np.arange(H)-y1)/60,0,1)[:,None,None]; img=sharp(img).astype(np.float32); img=img*(1-m)+b.astype(np.float32)*m
    else:
        h=mixf(s[5],s[6],u)*(1-punch); z=H/h; cx=mixf(s[3],s[4],u); cy=min(max(mixf(s[7],s[8],u),h/2),720-h/2); M=np.float32([[z,0,540-z*cx],[0,z,960-z*cy]]); img=sharp(cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)*GR
    n=np.random.default_rng(int(t*30)).normal(0,2.2,(H//2,W//2)).astype(np.float32); img+=cv2.resize(n,(W,H))[...,None]
    for a,b,x in TX:
        if a<=t<b: e=eo(seg(t,a,a+.22)); put(img,x,540,1540+int(36*(1-e)),1,e*(1-seg(t,b-.12,b)))
    if S[4][0]+.7<t<T[2]: put(img,USB,540,1275 if 0 else 230,1,eo(seg(t,S[4][0]+.7,S[4][0]+.95)))
    if T[4]<t<T[5]:
        q=1-seg(t,T[5]-.15,T[5])
        put(img,C1,540,1470,max(.01,back(seg(t,T[4]+.05,T[4]+.3))),q)
        if SITE: put(img,U1,540,1420,1,q*eo(seg(t,T[4]+1.2,T[4]+1.5))); put(img,U2,540,1540,max(.01,back(seg(t,T[4]+1.3,T[4]+1.6))),q)
        else: put(img,C2,540,1430,1,q*eo(seg(t,T[4]+1.2,T[4]+1.5))); put(img,C3,540,1580,max(.01,back(seg(t,T[4]+2.0,T[4]+2.3))*(1+.02*math.sin(t*7))),q)
    if t>=T[5]: put(img,E1,540,1560,max(.01,back(seg(t,T[5],T[5]+.3))))
    put(img,AI,170,1870); return img
json.dump(dict(V=[(v,t) for v,t in zip(V,T)],TOT=TOT,pop=[T[4]+2.05],tick=[T[1]+1.9],boom=[4.18,T[3]],whoosh=[3.95,T[4]-.15],mus=('electro','Em-C-G-D',104),mv=.115),open(O+'_ev.json','w')); print([round(x,2) for x in T],round(TOT,2))
frame=lambda n: np.clip(scene(n/FPS),0,255).astype(np.uint8)
if MD=='test':
    ts=[float(x) for x in sys.argv[2].split(',')]; fs=[cv2.resize(frame(int(x*30)),(360,640),interpolation=cv2.INTER_AREA) for x in ts]; k=6; fs+=[np.zeros_like(fs[0])]*(-len(fs)%k); cv2.imwrite('sh_'+O+'.jpg',np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p '+O+'_v.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(TOT*FPS)): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
