import sys,re
src=open('crd.py').read()
MODE=[m for m in('full','short','tt') if m in sys.argv][0]; SHORT=MODE!='full'
pre=src[:src.index("V=['reel-photo-hot-reader")]; pre=pre.replace("crd/f{i:04d}","led/f{i:04d}").replace("SITE=len(sys.argv)>1 and 'tt' in sys.argv","SITE=MODE=='tt'")
pre=re.sub(r"CLEAN=\[.*\]\n","CLEAN=[((0,106),(70,480,720,640)),((112,322),(500,470,1190,620)),((336,440),(620,480,1190,620)),((448,556),(540,480,1190,620)),((562,665),(600,480,1190,620)),((672,785),(600,480,1190,620))]\n",pre)
pre=pre.replace("(mn>bl+14)&(mn>95)","(mn>bl+9)&(mn>150)")
exec(pre)
P='reel-photo-hot-led-'; V=[P+'6' if 1 else '',P+'s' if SHORT else P+'2']+([] if SHORT else [P+'3',P+'4'])+['reel-bike-hot-site' if SITE else P+'5','reel-bike-hot-follow']
D=[dur(v) for v in V]; T=[.05]
for k in range(len(V)-1): T.append(T[-1]+D[k]+(-.38 if k<len(V)-3 else -.3 if k==len(V)-3 else -.2))
TOT=T[-1]+D[-1]+.4; TC,TF=T[-2],T[-1]
im=cv2.imread('/home/claude/yoramdikman-del/photo-store/media/1005001382470998/img_04.jpg')
def por(x0,y0): a=im[y0:y0+186,x0:x0+208]; a=cv2.resize(a,(1080,966),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),3.2); return cv2.addWeighted(a,1.7,b,-.7,0)
PA=dict(dark=por(136,406),lit=por(583,406),warm=por(136,604),cool=por(583,604))
def wipe(a,b,u,t,ut):   # מעבר בין שתי תמונות של הספק
    k=1.0+.05*ut; bg=lambda q:cv2.resize(cv2.GaussianBlur(cv2.resize(q,(135,240)),(0,0),9),(W,H))
    def fr_(q): f=cv2.convertScaleAbs(bg(q),alpha=.7).astype(np.float32); s=cv2.warpAffine(q,np.float32([[k,0,540-540*k],[0,k,483-483*k]]),(1080,966),borderMode=cv2.BORDER_REPLICATE); m=np.clip(np.minimum(np.arange(966)/130,(965-np.arange(966))/130),0,1)[:,None,None]; m=m*m*(3-2*m); f[330:1296]=f[330:1296]*(1-m)+s*m; return f
    A=fr_(a); B=A if a is b else fr_(b); x=int(-20+u*(W+40)); r=A
    if x>0: r=A.copy(); r[:,:min(x,W)]=B[:,:min(x,W)]
    if 0<x<W and a is not b: r[400:1230,max(0,x-2):x+2]=255
    return r
# (התחלה, סוג, ...) מהיר לקרוא: צילום = פריים ראשון, אחרון, מרכז x, גובה, מרכז y
t1=T[1]
import re as _r
_e=subprocess.run(['ffmpeg','-i',A_+V[0]+'.mp3','-af','silencedetect=n=-32dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
SL=[(float(x),float(y)) for x,y in zip(_r.findall(r'silence_start: ([\d.]+)',_e),_r.findall(r'silence_end: ([\d.]+)',_e))]; print('sil',SL)
mid=[x for x in SL if .8<x[0]<D[0]-.7]; q1=mid[0][1]+T[0]-.05; q2=(mid[1][1] if len(mid)>1 else (q1+t1)/2)+T[0]-.05
S=[(0,'w','dark','dark',.4,.5),(q1,'v',690,740,800,850,640,560,320,300),(q2,'w','dark','lit',.05,.55)]
PH=(452,470,600,620,700,640,360,345); CM=(4,48,505,505,500,470,252,250); RT_=(47,78,505,505,500,480,252,250)
if SHORT: S+=[(t1,'v')+RT_,(t1+1.15,'w','warm','cool',.25,.75),(t1+2.2,'v')+PH]
else:
    t2,t3=T[2],T[3]; m2=t1+D[1]*.52
    S+=[(t1,'v')+CM,(m2,'v')+PH,(t2,'v')+RT_,(t2+1.5,'v',120,139,650,650,580,540,290,290),(t2+2.6,'w','warm','cool',.15,.75),(t3,'v',244,310,650,650,600,560,350,350),(t3+D[3]*.5,'v',352,420,640,640,500,470,252,250)]
S+=[(TC,'e',812,970)]
gy=np.linspace(0,1,H,dtype=np.float32)[:,None]; GR=((1-.82*np.clip((gy-.58)/.28,0,1)**1.05)*(1-.25*np.clip((.14-gy)/.14,0,1)))[...,None]
def cap(a,b=None,s=92): return lines([(a,head(s),wh)]+([(b,head(s),AM)] if b else []),gap=int(s*1.16),h=460)
TX=[(.05,q1-.03,cap('הפנים חשוכות','בשיחות וידאו?')),(q1,q2-.03,cap('זה לא','הטלפון.',104)),(q2,t1-.05,cap('זה','האור!',130))]
if SHORT: TX+=[(t1+.05,t1+1.12,cap('מסתובב','לכל כיוון')),(t1+1.2,t1+2.17,cap('אור חם','או קר')),(t1+2.25,TC-.05,cap('למצלמה','ולטלפון'))]
else: TX+=[(t1+.05,m2-.03,cap('מתלבש','על המצלמה')),(m2+.03,t2-.05,cap('וגם','על הטלפון')),(t2+.05,t2+1.42,cap('מסתובב','לכל כיוון')),(t2+1.5,t3-.05,cap('אור חם או קר,','חלש או חזק')),(t3+.05,TC-.05,cap('נטען. שעתיים','בעוצמה מלאה'))]
NOTE=label('עם תפס מתאים, נמכר בנפרד או בערכה',body(40),wh,(0,0,0,150),30,14); NOTE=label('עם תפס מתאים לטלפון',body(42),wh,(0,0,0,150),30,14); MK=label('לפי היצרן',body(42),wh,(0,0,0,150),30,14); DEM=label('הדגמה של היצרן',body(38),wh,(0,0,0,150),28,12)
AI=label('קריינות: קול AI',body(28),(225,230,235),(0,0,0,110),20,8)
C1=cap('רוצים אחד כזה?' if SITE else 'רוצים את הקישור?',None,84); C2=label('כתבו בתגובה',body(60),wh); C3=label('פפאיה',head(150),INK,AM+(255,),70,20); E1=lines([('אהבתם?',head(108),wh),('תעקבו אחרינו',head(88),AM),('לעוד תוכן מעניין',head(88),AM)],h=460,gap=118); U1=label('הכתובת להקלדה',body(60),wh); U2=label('myripo.com/photo-store',body(66),INK,AM+(255,),44,22)
def sharp(a): b=cv2.GaussianBlur(a,(0,0),2.4); return cv2.addWeighted(a,1.5,b,-.5,0)
def scene(t):
    k=max(i for i,s in enumerate(S) if s[0]<=t+1e-6); s=S[k]; te=S[k+1][0] if k+1<len(S) else TOT; u=min(1,(t-s[0])/(te-s[0])); punch=.05*math.exp(-(t-s[0])*9)
    if s[1]=='w': img=wipe(PA[s[2]],PA[s[3]],eio(seg(u,s[4],s[5])),t,u)*GR
    elif s[1]=='e':
        a=at(mixf(s[2],s[3],u)).astype(np.float32); c_=np.median(a[338:346,20:60].reshape(-1,3),0); mk=np.zeros((720,1280),np.float32); mk[0:344,0:575]=1; mk=cv2.GaussianBlur(mk,(0,0),2.5)[...,None]; a=(a*(1-mk)+c_*mk).astype(np.uint8); z=1.5*(1+.04*u+punch); M=np.float32([[z,0,540-z*685],[0,z,700-z*330]]); img=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); img=sharp(img).astype(np.float32); y1=int(700+z*390)-190; m=np.clip((np.arange(H)-y1)/170,0,1)[:,None,None]; img=img*(1-m)+np.array([12,11,10],np.float32)*m
    else:
        h=mixf(s[6],s[7],u)*(1-punch); z=H/h; cx=mixf(s[4],s[5],eio(u) if abs(s[4]-s[5])>100 else u); cy=min(max(mixf(s[8],s[9],u),h/2),720-h/2); img=sharp(cv2.warpAffine((at(round(mixf(s[2],s[3],u))) if s[2]==47 else at(mixf(s[2],s[3],u))),np.float32([[z,0,540-z*cx],[0,z,960-z*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)*GR
    n=np.random.default_rng(int(t*30)).normal(0,2,(H//2,W//2)).astype(np.float32); img+=cv2.resize(n,(W,H))[...,None]
    for a,b,x in TX:
        if a<=t<b: e=eo(seg(t,a,a+.22)); put(img,x,540,1540+int(36*(1-e)),1,e*(1-seg(t,b-.12,b)))
    if s[1]=='w': put(img,DEM,540,240,1,eo(seg(t,s[0],s[0]+.2)))
    if s[1]=='v' and s[2]==452: put(img,NOTE,540,240,1,eo(seg(t,s[0]+.2,s[0]+.4)))
    if not SHORT and T[3]<t<TC: put(img,MK,540,240,1,eo(seg(t,T[3]+.6,T[3]+.85)))
    if TC<t<TF:
        q=1-seg(t,TF-.15,TF); put(img,C1,540,1470,max(.01,back(seg(t,TC+.05,TC+.3))),q)
        if SITE: put(img,U1,540,1420,1,q*eo(seg(t,TC+1.2,TC+1.5))); put(img,U2,540,1540,max(.01,back(seg(t,TC+1.3,TC+1.6))),q)
        else: put(img,C2,540,1430,1,q*eo(seg(t,TC+1.2,TC+1.5))); put(img,C3,540,1580,max(.01,back(seg(t,TC+2.0,TC+2.3))*(1+.02*math.sin(t*7))),q)
    if t>=TF: put(img,E1,540,1560,max(.01,back(seg(t,TF,TF+.3))))
    put(img,AI,170,1870); return img
O='led_'+MODE; MUS={'full':('chill','F-G-Em-Am',100),'short':('drive','Dm-Bb-C-Am',118),'tt':('bounce','C-G-Am-F',122)}[MODE]
json.dump(dict(V=[(v,t) for v,t in zip(V,T)],TOT=TOT,pop=[] if SITE else [TC+2.05],tick=[],boom=[q2+.1],whoosh=[q2-.05,TC-.15],mus=MUS,mv=.115),open(O+'_ev.json','w')); print(MODE,[round(x,2) for x in T],round(TOT,2))
frame=lambda n: np.clip(scene(n/FPS),0,255).astype(np.uint8)
if 'test' in sys.argv:
    ts=np.linspace(.4,TOT-1,18); fs=[cv2.resize(frame(int(x*30)),(300,533),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite(f'sh_{O}.jpg',np.vstack([np.hstack(fs[i:i+9]) for i in(0,9)]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {O}_v.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(TOT*FPS)): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
