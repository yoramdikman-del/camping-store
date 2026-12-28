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
def ld(k,x0,y0,x1,y1,q=4):   # חיתוך מתמונת ספק (קואורדינטות 800), q=רזולוציה
    a=cv2.imread(f'led5/{k}x4.png')[4*y0:4*y1,4*x0:4*x1]; a=a if q==4 else cv2.resize(a,None,fx=q/4,fy=q/4,interpolation=cv2.INTER_AREA); return a,x0,y0,q
PC=dict(phone=ld('m3',9,434,255,792),canon=ld('m3',545,434,791,792),gopro=ld('m7',402,2,798,398),two=ld('m4',0,0,800,800,3),batt=ld('m6',60,84,795,612,2),hero=ld('m8',0,0,800,800,2))
def pic(k,a,b,u):   # חלון: (שמאל, למעלה, רוחב) התחלה וסוף
    im,x0,y0,q=PC[k]; l,t_,w=[mixf(p,r,u) for p,r in zip(a,b)]; z=W/w; m=np.float32([[z/q,0,(x0-l)*z],[0,z/q,(y0-t_)*z]]); return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32),((130-l)*z,(494-t_)*z,z)
Yg,Xg=np.mgrid[0:H,0:W].astype(np.float32)
def lit(img,c,p):   # הדלקת הפנס: מחשיכה לאור שמתפשט מהפנס
    x,y,z=c; d=np.hypot(Xg-x,Yg-y); g=np.clip((p*2600-d)/700,0,1); g=g*g*(3-2*g); dk=img*np.array([.36,.30,.27],np.float32); fl=math.exp(-p*4)*min(1,p*12)
    return dk+(img-dk)*g[...,None]+(np.exp(-(d/(150*z*.9))**2)*150*fl)[...,None]
# (התחלה, סוג, ...) מהיר לקרוא: צילום = פריים ראשון, אחרון, מרכז x, גובה, מרכז y
t1=T[1]
import re as _r
_e=subprocess.run(['ffmpeg','-i',A_+V[0]+'.mp3','-af','silencedetect=n=-32dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
SL=[(float(x),float(y)) for x,y in zip(_r.findall(r'silence_start: ([\d.]+)',_e),_r.findall(r'silence_end: ([\d.]+)',_e))]; print('sil',SL)
mid=[x for x in SL if .8<x[0]<D[0]-.7]; q1=mid[0][1]+T[0]-.05; q2=(mid[1][1] if len(mid)>1 else (q1+t1)/2)+T[0]-.05
RT_=(47,78,505,505,500,480,252,250); GP=('gopro',(512,-22,226),(524,-14,205)); CN=('canon',(541,386,254),(552,398,232)); FN=('phone',(5,386,254),(18,394,228)); PAN=('two',(8,84,430),(376,304,424))
S=[(0,'p','phone',(-28,368,316),(-14,376,288),0),(q1,'p','phone',(28,520,206),(34,528,194),0),(q2,'p','phone',(-6,382,272),(5,388,250),1)]
if SHORT: S+=[(t1,'v')+RT_,(t1+1.15,'p')+PAN+(9,),(t1+2.3,'p')+CN+(2,),(t1+2.3+(TC-t1-2.3)*.5,'p')+FN+(2,)]
else:
    t2,t3=T[2],T[3]; m2=t1+D[1]*.52
    S+=[(t1,'p')+CN+(2,),(t1+(m2-t1)*.55,'p')+GP+(2,),(m2,'p')+FN+(2,),(t2,'v')+RT_,(t2+1.5,'v',268,312,672,672,600,560,350,350),(t2+2.6,'p')+PAN+(9,),(t3,'p','batt',(112,-28,590),(122,-10,560),2),(t3+D[3]*.62,'p','hero',(128,-105,580),(150,-75,530),2)]
S+=[(TC,'e',812,970)]
gy=np.linspace(0,1,H,dtype=np.float32)[:,None]; GR=((1-.82*np.clip((gy-.58)/.28,0,1)**1.05)*(1-.25*np.clip((.14-gy)/.14,0,1)))[...,None]
def cap(a,b=None,s=92): return lines([(a,head(s),wh)]+([(b,head(s),AM)] if b else []),gap=int(s*1.16),h=460)
TX=[(.05,q1-.03,cap('הפנים חשוכות','בשיחות וידאו?')),(q1,q2-.03,cap('זה לא','הטלפון.',104)),(q2,t1-.05,cap('זה','האור!',130))]
if SHORT: TX+=[(t1+.05,t1+1.12,cap('מסתובב','לכל כיוון')),(t1+1.2,t1+2.27,cap('אור חם','או קר')),(t1+2.35,TC-.05,cap('למצלמה','ולטלפון'))]
else: TX+=[(t1+.05,m2-.03,cap('מתלבש','על המצלמה')),(m2+.03,t2-.05,cap('וגם','על הטלפון')),(t2+.05,t2+1.42,cap('מסתובב','לכל כיוון')),(t2+1.5,t3-.05,cap('אור חם או קר,','חלש או חזק')),(t3+.05,TC-.05,cap('נטען. שעתיים','בעוצמה מלאה'))]
NOTE=label('עם תפס מתאים, נמכר בנפרד או בערכה',body(40),wh,(0,0,0,150),30,14); NOTE=label('עם תפס מתאים לטלפון',body(42),wh,(0,0,0,150),30,14); MK=label('לפי היצרן',body(42),wh,(0,0,0,150),30,14); DEM=label('הדמיה',body(38),wh,(0,0,0,150),28,12)
AI=label('קריינות: קול AI',body(28),(225,230,235),(0,0,0,110),20,8)
C1=cap('רוצים אחד כזה?' if SITE else 'רוצים את הקישור?',None,84); C2=label('כתבו בתגובה',body(60),wh); C3=label('פפאיה',head(150),INK,AM+(255,),70,20); E1=lines([('אהבתם?',head(108),wh),('תעקבו אחרינו',head(88),AM),('לעוד תוכן מעניין',head(88),AM)],h=460,gap=118); U1=label('הכתובת להקלדה',body(60),wh); U2=label('myripo.com/photo-store',body(66),INK,AM+(255,),44,22)
def sharp(a): b=cv2.GaussianBlur(a,(0,0),2.4); return cv2.addWeighted(a,1.5,b,-.5,0)
def scene(t):
    k=max(i for i,s in enumerate(S) if s[0]<=t+1e-6); s=S[k]; te=S[k+1][0] if k+1<len(S) else TOT; u=min(1,(t-s[0])/(te-s[0])); punch=.05*math.exp(-(t-s[0])*9)
    if s[1]=='p':
        v=u if s[5]!=9 else eio(seg(u,.28,.78)); k_=1-punch
        img,c=pic(s[2],s[3],s[4],v)
        if s[5]<2: img=lit(img,c,max(0,t-s[0]-.02)*1.5 if s[5] else 0)
        img=img*GR
    elif s[1]=='e':
        a=at(mixf(s[2],s[3],u)).astype(np.float32); c_=np.median(a[338:346,20:60].reshape(-1,3),0); mk=np.zeros((720,1280),np.float32); mk[0:344,0:575]=1; mk=cv2.GaussianBlur(mk,(0,0),2.5)[...,None]; a=(a*(1-mk)+c_*mk).astype(np.uint8); z=1.5*(1+.04*u+punch); M=np.float32([[z,0,540-z*685],[0,z,700-z*330]]); img=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); img=sharp(img).astype(np.float32); y1=int(700+z*390)-190; m=np.clip((np.arange(H)-y1)/170,0,1)[:,None,None]; img=img*(1-m)+np.array([12,11,10],np.float32)*m
    else:
        h=mixf(s[6],s[7],u)*(1-punch); z=H/h; cx=mixf(s[4],s[5],eio(u) if abs(s[4]-s[5])>100 else u); cy=min(max(mixf(s[8],s[9],u),h/2),720-h/2); img=sharp(cv2.warpAffine((at(round(mixf(s[2],s[3],u))) if s[2]==47 else at(mixf(s[2],s[3],u))),np.float32([[z,0,540-z*cx],[0,z,960-z*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)*GR
    n=np.random.default_rng(int(t*30)).normal(0,2,(H//2,W//2)).astype(np.float32); img+=cv2.resize(n,(W,H))[...,None]
    for a,b,x in TX:
        if a<=t<b: e=eo(seg(t,a,a+.22)); put(img,x,540,1540+int(36*(1-e)),1,e*(1-seg(t,b-.12,b)))
    if s[1]=='p' and s[5]<2: put(img,DEM,540,185,1,eo(seg(t,s[0],s[0]+.2)))
    if s[1]=='p' and s[2]=='phone' and s[5]==2: put(img,NOTE,540,185,1,eo(seg(t,s[0]+.2,s[0]+.4)))
    if not SHORT and T[3]<t<TC: put(img,MK,540,185,1,eo(seg(t,T[3]+.6,T[3]+.85)))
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
