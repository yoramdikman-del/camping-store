import sys,math,subprocess,json,cv2,numpy as np
ITEM,MD,ARG=sys.argv[1],sys.argv[2],(sys.argv[3] if len(sys.argv)>3 else '')
import render as R
from render import over,pose,pil,lines,seg,eio,eo,back,mixf,cl,head,body,Image,ImageDraw,ImageFilter,glow
W,H,FPS=1080,1920,30; wh=(255,255,255); A_='/home/claude/voice-studio/audio/'
dur=lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',A_+f+'.mp3']))
BK=dict(acc=(200,230,60),ink=(18,22,26),bg=(74,84,48)); PH=dict(acc=(251,186,38),ink=(20,28,50),bg=(110,95,70))
CFG=dict(
 sensor=dict(d='sensor',b=BK,t1=['באיזה קצב','אתם רוכבים?'],t2=['חיישן קטן','אלחוטי'],w='אבטיח',wf='avatiach',lab=[('קדנס או מהירות',760,1500),('Bluetooth ו-ANT+',330,1500),('מחשב הדרך לא כלול',540,1660)]),
 bell=dict(d='bell',b=BK,t1=['תקשיבו','לזה!'],t2=['רק 24 גרם','על הכידון'],w='קינמון',wf='kinamon',lab=[('צליל חד',790,1500),('צמוד לכידון',310,1500),('אלומיניום ופלדה',540,1660)]),
 light=dict(d='light',b=BK,t1=['מחשיך מוקדם?','הנה הפתרון'],t2=['400 לומן','על הדרך'],w='מגדלור',wf='migdalor',lab=[('נטען ב-Type-C',760,1500),('עמיד במים IPX6',300,1500),('3 עוצמות והבהוב',540,1660)]),
 strap=dict(d='strap',b=PH,t1=['חסרה לכם','יד פנויה?'],t2=['משתחררת','בשנייה'],w='חרגול',wf='hargol',lab=[('מיקרופייבר רך',770,1500),('שחרור מהיר',310,1500)]),
 rat=dict(d='rat',b=BK,t1=['סט קטן.','מה יש בפנים?'],t2=['הכול בסט','אחד מתקפל'],w='',wf='',lab=[('10 ביטים',540,1540),('רצ׳ט דו-כיווני',540,1540),('2 ידיות לצמיג',540,1540)]),
 pump=dict(d='pump',b=BK,t1=['כמה זמן לנפח','צמיג?'],t2=['מגיעה ללחץ','ונעצרת לבד'],w='עפיפון',wf='afifon',lab=[('אופניים, רכב וכדור',540,1540),('מטעינה גם טלפון',540,1540)]),
 cage=dict(d='cage',b=BK,t1=['שני ברגים','וזה עליכם'],t2=['איזה צבע','אתם?'],w='קיפוד',wf='kipod',lab=[('קל וגמיש',540,1590)]),
 saddle=dict(d='saddle',b=BK,t1=['שעה על האוכף.','איך מרגיש?'],t2=['חריץ באמצע','פחות לחץ'],w='זברה',wf='zebra',lab=[('חריץ מרכזי',780,1540),('אף קצר',300,1540)]),
 grip=dict(d='grip',b=PH,t1=['רוצים גם להיות','בתמונה?'],t2=['קליק אחד','וזו חצובה'],w='קרנף',wf='karnaf',lab=[('51 גרם',800,1540),('עד 1.5 ק״ג',300,1540)]),
 mag=dict(d='mag',b=PH,t1=['שימו לב','לטלפון'],t2=['נצמד, מסתובב','ומתקפל'],w='ביבר',wf='biver',lab=[('נצמד במגנט',540,1540),('מסתובב 360°',540,1540),('הטלפון והמצלמה לא כלולים',540,1540)]),
 bag=dict(d='bag',b=BK,t1=['הכול על הגב?','יש מקום טוב יותר'],t2=['הכול','בהישג יד'],w='אננס',wf='ananas',lab=[('התכולה לא כלולה',540,1540),('פסים מחזירי אור',540,1540)]),
 mtool=dict(d='bk',b=BK,t1=['בורג השתחרר?','לא חוזרים ברגל'],t2=['16 ב-1','בכיס אחד'],w='ינשוף',wf='yanshuf',lab=[('',0,0)]),
 selfie=dict(d='selfie',b=PH,t1=['מי תמיד מצלם','ולא בתמונה?'],t2=['נוגעים ברצפה','והוא נפתח'],w='',wf='',url='myripo.com/photo-store',lab=[('עד 180 ס״מ',540,1640),('שלט אלחוטי',540,1640)]),
 vestc=dict(d='vestc',b=dict(acc=(255,140,50),ink=(12,38,30),bg=(50,80,55)),t1=['לילה קר','בשטח?'],t2=['5 משטחי חימום','לחיצה אחת'],w='תמר',wf='tamar',lab=[('3 עוצמות חום',790,1560),('סוללה ניידת USB',330,1560)]),
 vest=dict(d='vest',b=BK,t1=['קר בחוץ?','חמים בפנים'],t2=['5 משטחי חימום','3 עוצמות חום'],w='ערמון',wf='armon',lab=[('לחיצה אחת',790,1560),('סוללה ניידת USB',330,1560)]))
c=CFG[ITEM]; ACC,INK=c['b']['acc'],c['b']['ink']; D=c['d']
NP='reel-photo-hot-' if ITEM in('strap','grip','mag','selfie') else 'reel-camp-hot-' if ITEM=='vestc' else 'reel-bike-hot-'; WF='reel-bike-hot-word-'+c['wf'] if c['w'] else 'reel-bike-hot-site'
v1,v2,v3,v4=dur(NP+f'{ITEM}-1'),dur(NP+f'{ITEM}-2'),dur(WF),dur('reel-bike-hot-follow')
S1=.1; S2=max(4.2,S1+v1+.2); S3=S2+v2+.35; S4=S3+v3+.12; TOT=S4+v4+.1; TP,TB,TR,TE=1.12,S3-.75,S3-.05,S4-.05
if MD=='times': print(json.dumps(dict(S=[S1,S2,S3,S4],TOT=TOT,w=WF,TB=TB,TE=TE))); sys.exit()
sc=[cv2.imread(f'{D}/sc/{k:02d}.png') for k in range(25)]; full=sc[24]; empty=cv2.imread(f'{D}/sc/empty.png')
BG=np.ones((H,W,3),np.float32)*np.array(INK[::-1],np.float32)+glow(540,950,460)*np.array(c['b']['bg'],np.float32)*.9
def prep(f,s=2):
    p=R.pm(cv2.imread(f,-1)); p=np.clip(cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC),0,255); b=cv2.GaussianBlur(p[...,:3],(0,0),2); p[...,:3]=np.minimum(np.clip(p[...,:3]+.4*(p[...,:3]-b),0,255),p[...,3:]); return p
def pill(t,size=56):
    f=head(size); w=int(ImageDraw.Draw(Image.new('L',(9,9))).textlength(t,font=f,direction='rtl',language='he'))+90; im=Image.new('RGBA',(w+60,190),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([30,44,w+30,164],60,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im); d.rounded_rectangle([30,30,w+30,150],60,fill=wh,outline=ACC,width=7); d.text((w/2+30,90),t,font=f,fill=INK,anchor='mm',direction='rtl',language='he'); return pil(im)
def ctacard():
    im=Image.new('RGBA',(1000,620),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([40,50,960,540],60,fill=(0,0,0,190)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); d=ImageDraw.Draw(im); d.rounded_rectangle([40,30,960,520],60,fill=INK,outline=ACC,width=8); d.polygon([(700,515),(790,515),(790,600)],fill=ACC)
    T=lambda y,t,f,co: d.text((500,y),t,font=f,fill=co,anchor='mm',direction='rtl',language='he')
    if not c['w']: T(130,'רוצים אחד כזה?',head(76),wh); d.rounded_rectangle([90,205,910,335],44,fill=ACC); d.text((500,270),c.get('url','myripo.com/bike-store'),font=head(56 if 'url' in c else 64),fill=INK,anchor='mm'); T(425,'הכתובת מחכה לכם כאן',head(56),wh); return pil(im)
    T(120,'רוצים את הקישור? כתבו בתגובה',head(54),wh); d.rounded_rectangle([190,190,810,370],44,fill=ACC); T(280,c['w'],head(130),INK); T(445,'ונשלח לכם בהודעה פרטית',head(54),wh); return pil(im)
CTA=ctacard(); LAB=[pill(x[0]) for x in c['lab']]
fz=lambda a: head(min(116,int(116*11/max(8,len(a)))) if len(a)>11 else 116)
T1=lines([(c['t1'][0],fz(c['t1'][0]),wh),(c['t1'][1],fz(c['t1'][1]),ACC)]); T2=lines([(c['t2'][0],fz(c['t2'][0]),wh),(c['t2'][1],fz(c['t2'][1]),ACC)])
T3=lines([('אהבתם?',head(150),wh),('תעקבו אחרינו',head(100),ACC),('לעוד תוכן מעניין',head(88),ACC)],h=560,gap=150)
shadow=np.zeros((400,900,4),np.float32); cv2.ellipse(shadow,(450,200),(330,70),0,0,360,(0,0,0,190),-1); shadow=cv2.GaussianBlur(shadow,(0,0),36)
blurp=cv2.resize(cv2.GaussianBlur(cv2.resize(empty,(270,480)),(0,0),7),(W,H)).astype(np.float32)*.30
def ring(img,x,y,p,co=None):
    if 0<p<1: o=img.copy(); cv2.circle(o,(x,y),int(40+190*eo(p)),co or (20,90,232),int(16*(1-p))+3,cv2.LINE_AA); img[:]=img*p+o*(1-p)
def page(t): return (sc[min(24,int(t/.85*24.99))] if t<.85 else full if (t<TP or t>=TR) else empty).astype(np.float32)
def tilt(img,pg,k,t,dim):
    p=np.dstack([pg*dim,np.full((H,W),255,np.float32)]); d=(t-1.7)*k; over(img,p,pose(p,540,mixf(960,1270,k),mixf(1,.8,k),-3*k+.6*k*d,8*k*math.sin(d*.6),-52*k))
def pop(img,l,t,a,b,x,y,s=1):
    if a<t<b+.15: over(img,l,pose(l,x,y,s*mixf(.5,1,back(seg(t,a,a+.35)))),seg(t,a,a+.12)*(1-seg(t,b,b+.15)))
def labels(img,t,first=.7):
    n=len(LAB); st=(TB-S2-first-.5)/n; LT=dict(rat=[.35,1.25,2.45],mag=[.35,1.65,3.2],bag=[.35,2.95],selfie=[1.6,3.25],mtool=[99]).get(ITEM)
    if LT:
        for i,(l,(tx,x,y)) in enumerate(zip(LAB,c['lab'])): pop(img,l,t,S2+LT[i],S2+LT[i+1]-.12 if i<n-1 else TB-.1,x,y)
        return
    if ITEM=='pump':
        pop(img,LAB[0],t,S2+.4,S2+2.0,540,1540); pop(img,LAB[1],t,S2+2.15,TB-.1,540,1540); return
    for i,(l,(tx,x,y)) in enumerate(zip(LAB,c['lab'])): pop(img,l,t,S2+first+i*st,TB-.1,x,y)
_y=1470
_w=[l.shape[1]-60 for l in LAB]
if len(LAB)>1 and c['lab'][0][1]!=c['lab'][1][1] and (_w[0]+_w[1])/2+20>abs(c['lab'][0][1]-c['lab'][1][1]): c['lab']=[(x[0],540,1440+i*140) for i,x in enumerate(c['lab'])]
K=lambda t: eio(seg(t,1.12,1.75))*(1-eio(seg(t,TB,TR)))
def leap(img,l,C0,t,s1,cy=960,sg=1):   # יציאה מהכרטיס וחזרה אליו; מחזיר True אם טיפל בזמן הזה
    if t<1.62: z=eio(seg(t,TP,1.62))
    elif t>=TB: z=1-eio(seg(t,TB,TR))
    else: return False
    over(img,shadow,pose(shadow,540,1450,1),.85*z); over(img,l,pose(l,mixf(C0[0],540,z),mixf(C0[1],cy,z)-110*math.sin(math.pi*z),mixf(C0[2],s1*(1+.25*math.sin(z*math.pi)),z),-12*z*sg*math.sin(z*3),22*math.sin(z*math.pi),0)); return True
kq=985/800
if ITEM=='bell':
    M_=prep('b1/bell.png'); C0=(47.5+(20+380)*kq,479+(110+325)*kq,kq/2); DG=[2.55,3.4]+[S2+3.0]
    def fx(img,t):
        i=[x for x in DG if x<=t<x+.9]
        for x in i:
            for j in range(4):
                p=(t-x-j*.11)/.85
                if 0<p<1: o=img.copy(); cv2.ellipse(o,(540,930),(int(260+640*p),int(260+640*p)),0,0,360,ACC[::-1],int(34*(1-p))+4,cv2.LINE_AA); a=min(1,1.5*(1-p)); img[:]=img*(1-a)+o*a
        q=sum(math.exp(-(t-x)*7) for x in i); over(img,shadow,pose(shadow,540,1330,1.1),.85); s=.62*(1+.08*q)
        over(img,M_,pose(M_,540+16*q*math.sin(t*95),930+10*math.sin(t*2.2),s,5*math.sin(t*1.5)+7*q*math.sin(t*80),18*math.sin(t*1.3)))
        if q>.05: img[:]=np.roll(img,(int(10*q*math.sin(t*110)),int(12*q*math.cos(t*97))),(0,1))
    FXD=dict(ding=DG)
if ITEM=='light':
    M_=prep('b1/light.png'); C0=(47.5+400*kq,479+(70+360)*kq,kq/2); LENS=(227*2,551*2)
    yy2,xx2=np.mgrid[0:H:4,0:W:4].astype(np.float32); on0=1.95
    def beam(P,ang):
        dx,dy=xx2-P[0],yy2-P[1]; r=np.sqrt(dx*dx+dy*dy)+1; ca=(dx*math.cos(ang)+dy*math.sin(ang))/r; m=np.clip((ca-math.cos(.46))/(1-math.cos(.46)),0,1)**.6*np.exp(-r/1150)*np.clip(r/40,0,1); return cv2.GaussianBlur(cv2.resize(m,(W,H)),(0,0),9)[...,None],np.exp(-r*r/(2*70**2))
    def L(t): return 0 if t<on0 else [.9,.1,.8,.2,1,1][int((t-on0)*30)] if t<on0+.2 else 1
    def fx(img,t):
        an=7*math.sin((t-1.6)*1.5); Mx=pose(M_,650,850+10*math.sin(t*2),.56,an,10*math.sin(t*1.1)); P=cv2.perspectiveTransform(np.float32([[LENS]]),Mx)[0,0]; l=L(t); lit=getattr(fx,'raw',img)
        b,g=beam(P,math.radians(107+an)); img+=lit*(b*l*2.6)*np.array([1.05,1,.95],np.float32)+b*l*np.array([70,62,55],np.float32); over(img,M_,Mx); g=cv2.resize(g,(W,H))[...,None]; img+=g*l*np.array([255,245,235],np.float32)
    FXD=dict(click=[1.95])
if ITEM=='sensor':
    M_=prep('b1/sensorA.png'); Mb=prep('b1/sensorB.png'); S3d=prep('b1/sensor3d.png',2); GPS=prep('b1/gps.png',1.2); C0=(47.5+260*.985,479+605*.985,.985/2); C1=(47.5+745*.985,479+605*.985,.985/2)
    nums={n:lines([(str(n),head(190),wh),('סל״ד',head(70),ACC)],w=700,h=420,gap=160) for n in range(60,95)}
    def fx(img,t):
        if t<S2:
            u=t-1.62; ph=u*2.0+u*u*.95; r=330*eo(cl(u/.4)); o=img.copy(); cv2.circle(o,(540,980),int(r),(235,235,235),10,cv2.LINE_AA); img[:]=img*.65+o*.35
            for j in range(9): a=ph-j*.09-math.pi/2; cv2.circle(img,(int(540+r*math.cos(a)),int(980+r*math.sin(a))),int(60-j*5),tuple(x*(.55-.05*j) for x in ACC[::-1]),-1,cv2.LINE_AA) if False else None
            a=ph-math.pi/2; over(img,M_,pose(M_,540+r*math.cos(a),980+r*math.sin(a),.34,math.degrees(a)+90)); n=int(60+34*eo(cl(u/2.2))); over(img,nums[min(94,n)],pose(nums[n],540,1010,1),cl(u/.3))
        else:
            u=t-S2; e=back(cl(u/.4)); over(img,shadow,pose(shadow,330,1290,.8),.8); over(img,S3d,pose(S3d,330,1080+8*math.sin(t*2),.52*e,4*math.sin(t*1.4),14*math.sin(t*1.2))); over(img,GPS,pose(GPS,800,900,.62*e,3*math.sin(t*1.1),-12))
            for j in range(3):
                p=(u*1.1-j*.28)%1.0; o=img.copy(); cv2.ellipse(o,(430,1030),(int(60+230*p),int(60+230*p)),-28,-38,38,ACC[::-1],12,cv2.LINE_AA); a=.9*(1-p)*cl((u-.4)/.2); img[:]=img*(1-a)+o*a
    FXD=dict(tick=[1.7+.5*i for i in range(5)])
if ITEM=='strap':
    M_=prep('b1/strap1.png',1.6); ys,xs=np.where(M_[...,3]>30); M_=M_[ys.min():ys.max(),xs.min():xs.max()]; CN=prep('b1/conn.png',1.5); C0=(760,950,.12)
    def fx(img,t):
        if t<S2:
            u=t-1.62; a=16*math.exp(-u*.35)*math.cos(u*3.4); r=math.radians(-38+a); over(img,shadow,pose(shadow,560,1500,1),.6)
            over(img,M_,pose(M_,560+math.sin(math.radians(-a))*300,960+10*math.sin(t*2),.80,38+a-38,10*math.sin(t*1.4)))
        else:
            u=t-S2; e=back(cl(u/.4)); sn=max(0,1-abs(u-1.15)/.12); over(img,shadow,pose(shadow,540,1300,1.2),.8); over(img,CN,pose(CN,540-60*sn,970+8*math.sin(t*2),.66*e*(1+.05*sn),6*math.sin(t*1.3),8*math.sin(t*1.1)))
            if sn>0: img+=(255-img)*.22*sn
    FXD=dict(click=[S2+1.15])
if ITEM in('vest','vestc'):
    M_=prep('b1/vest2.png'); VI=prep('b1/vestin.png'); C0=(140+390,785+335,.5); RNG=np.random.default_rng(4); FL=RNG.random((130,4))
    nz=sum(cv2.resize(cv2.GaussianBlur(RNG.random((g*16,g*9)).astype(np.float32),(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC)*q for g,q in((3,.6),(9,.9),(24,1.0),(60,.8)))/3.3; yy3,xx3=np.mgrid[0:H,0:W].astype(np.float32); ed=np.clip(np.maximum(abs(xx3-540)/540,abs(yy3-960)/960)*2.1-1.15+2.2*(nz-.5),0,1)[...,None]; HT=2.55
    SP=[(75,190),(150,190),(231,100),(200,193),(263,193)]; SP=[((x)/360*780*2,(y)/360*780*2) for x,y in SP]   # נקודות החום בתמונה
    IP=[(174,43),(68,130),(142,158),(208,158),(270,128)]; IP=[(x/360*810*2,y/360*810*2) for x,y in IP]
    def frost(img,t):
        a=cl(seg(t,1.2,1.7))*(1-eio(seg(t,HT,HT+1.3)))
        if a>0:
            img[:]=img*(1-.8*ed*a)+np.array([250,240,225],np.float32)*.8*ed*a
        sa=cl(seg(t,1.0,1.5))*(1-seg(t,TB,TR))*(1 if t<S2 else .55); o=np.zeros((H,W,3),np.uint8)
        for x,y,v,q in FL: cv2.circle(o,(int(x*W+30*math.sin(t*2+q*9)),int(((y+t*(.16+.2*v))%1.05)*H)),int(3+7*v),(255,250,245),-1,cv2.LINE_AA)
        img+=o.astype(np.float32)*.65*sa
    def heat(img,l,M,pts,t,t0,sig):
        h=cl((t-t0)/.6)
        if h>0:
            q=(.6+.4*math.sin(t*5))*h
            for i,p in enumerate(pts): x,y=cv2.perspectiveTransform(np.float32([[p]]),M)[0,0]; img+=glow(float(x),float(y),sig)*np.array([20,95,255],np.float32)*.75*q
    def fx(img,t):
        over(img,shadow,pose(shadow,540,1420,1.2),.7)
        if t<S2: M=pose(M_,540,960+10*math.sin(t*2),.64,2.5*math.sin(t*1.4),12*math.sin(t*1.2)); over(img,M_,M); heat(img,M_,M,SP,t,HT,75)
        else: u=t-S2; M=pose(VI,540,980+10*math.sin(t*2),.60*back(cl(u/.4)),3*math.sin(t*1.3),12*math.sin(t*1.1)); over(img,VI,M); heat(img,VI,M,IP,t,S2+.4,70)
    FXD=dict(wind=[1.1],warm=[HT])

def flt(img,l,t,x,y,s,ay=14,az=3): over(img,l,pose(l,x,y+10*math.sin(t*2),s,az*math.sin(t*1.4),ay*math.sin(t*1.2)))
def snap(img,t,x0): 
    a=max(0,1-abs(t-x0)/.1)
    if a>0: img+=(255-img)*.3*a
def crop(p): ys,xs=np.where(p[...,3]>30); return p[ys.min():ys.max()+1,xs.min():xs.max()+1]
if ITEM=='rat':
    q=985/1500; M_=prep('b2/ratclosed.png',1); C0=(47.5+(760+320)*q,479+(200+585)*q,q); OP=crop(prep('b2/ratopen.png',1)); WR=prep('b2/wrench.png',2); BT=[prep(f'b2/bit{i}.png',2) for i in range(10)]; LV=[prep(f'b2/lev{i}.png',2.4) for i in(1,2)]; OT=2.75; S2b=S2+1.2; S2c=S2+2.4
    def bits(img,t,t0,R0=430):
        for i,l in enumerate(BT):
            u=t-t0-i*.05
            if u>0: e=back(cl(u/.45)); a=math.radians(-90+36*i+t*22); over(img,l,pose(l,540+R0*e*math.cos(a),990+R0*.98*e*math.sin(a),.62*cl(u/.2),math.degrees(a)+90))
    def fx(img,t):
        if t<OT: u=(t-1.62)/(OT-1.62); over(img,shadow,pose(shadow,540,1480,1),.8); over(img,M_,pose(M_,540+(10*math.sin(t*70) if u>.72 else 0),960,.72,0,28*math.sin(u*6.28)))
        elif t<S2b: bits(img,t,OT); over(img,OP,pose(OP,540,990,.50*mixf(.7,1,back(cl((t-OT)/.35))),4*math.sin(t*1.4),10*math.sin(t*1.2)))
        elif t<S2c:
            u=t-S2b; e=back(cl(u/.35)); a=52*math.sin(u*5.2); r=math.radians(a); L=390; over(img,WR,pose(WR,540-L*math.sin(r)*1,860+L*math.cos(r)-60,.92*e,a)); o=img.copy(); d=math.cos(u*5.2)>0; cv2.ellipse(o,(540,800),(330,330),0,*((205,335) if True else (0,0)),ACC[::-1],12,cv2.LINE_AA); x=540+330*math.cos(math.radians(335 if not d else 205)); y=800+330*math.sin(math.radians(335 if not d else 205)); g=1 if not d else -1; cv2.fillPoly(o,[np.int32([(x-34,y-14),(x+34,y-14),(x+8*g,y+48)])],ACC[::-1],cv2.LINE_AA); img[:]=o*cl(u/.2)+img*(1-cl(u/.2))
        else:
            u=t-S2c; e=back(cl(u/.35)); over(img,shadow,pose(shadow,540,1440,1.1),.8); over(img,LV[0],pose(LV[0],540-330*e,960,1.05,-10*e)); over(img,LV[1],pose(LV[1],540+330*e,960,1.05,10*e)); flt(img,M_,t,540,960,.66)
        snap(img,t,OT)
    FXD=dict(click=[OT],tick=[S2b+.15+.15*i for i in range(12)])
if ITEM=='pump':
    q=985/1600; M_=prep('b2/pump.png',1.4); C0=(47.5+(40+570)*q,479+(500+365)*q,q/1.4); G0,G1=S2+1.3,S2+2.6; NUM={n:lines([(str(n),head(170),wh),('PSI',head(70),ACC)],w=560,h=400,gap=140) for n in range(0,121,2)}
    def fx(img,t):
        if t<S2:
            for j in range(3):
                p=(t*.9-j*.33)%1; o=img.copy(); cv2.circle(o,(540,980),int(260+330*p),ACC[::-1],int(16*(1-p))+2,cv2.LINE_AA); a=.6*(1-p)*cl((t-1.62)/.3); img[:]=img*(1-a)+o*a
            over(img,shadow,pose(shadow,540,1400,1.1),.8); flt(img,M_,t,540,980,.60)
        else:
            u=eio(seg(t,G0,G1)); n=int(120*u)//2*2; run=G0<t<G1; o=img.copy(); cv2.ellipse(o,(540,960),(455,455),0,150,390,(90,90,90),26,cv2.LINE_AA)
            if u>0: cv2.ellipse(o,(540,960),(455,455),0,150,150+240*u,ACC[::-1],30,cv2.LINE_AA)
            img[:]=o; sh=5*math.sin(t*120) if run else 0; k=1+.12*max(0,1-abs(t-G1-.08)/.15); flt(img,M_,t if not run else 0,540+sh,1010+sh,.50); over(img,NUM[n],pose(NUM[n],330,830,.95*k)); snap(img,t,G1)
    FXD=dict(click=[G0,G1],hum=[[G0,G1-G0]])
if ITEM=='cage':
    q=985/800; M_=prep('b2/cagered.png',2); C0=(47.5+(10+187)*q,479+(80+340)*q,q/2); BB=crop(prep('b2/cagebottle.png',2)); CS=[prep(f'b2/cage{n}.png',f) for n,f in(('red',1),('blue',2.2),('purple',2.1),('black',2.2))]; CH=[l.shape[0] for l in CS]; ON=[1.7,2.25,2.85,3.6]; POS=[(290,800),(790,800),(290,1270),(790,1270)]; BK_=2.75
    def fx(img,t):
        if t<BK_: over(img,shadow,pose(shadow,540,1480,1),.8); flt(img,M_,t,540,970,.70,24)
        elif t<S2: e=back(cl((t-BK_)/.35)); over(img,shadow,pose(shadow,540,1480,1.1),.8); flt(img,BB,t,540,980,.70*mixf(.75,1,e)); snap(img,t,BK_)
        else:
            act=max([i for i,x in enumerate(ON) if t>=S2+x],default=-1)
            for i in sorted(range(4),key=lambda i:i==act):
                l=CS[i]; e=back(cl((t-S2-.06*i)/.4)); z=back(cl((t-S2-ON[i])/.25)) if i==act else 0; x,y=POS[i]; over(img,l,pose(l,mixf(x,540,.12*z),mixf(y,1035,.12*z),460/CH[i]*max(.01,e)*(1+.38*z),0,16*math.sin(t*1.4+i)),1 if act<0 or i==act else .45)
    FXD=dict(click=[BK_],tick=[S2+x for x in ON])
if ITEM=='saddle':
    q=985/800; M_=prep('b2/saddle.png',2); C0=(47.5+(70+315)*q,479+(20+380)*q,q/2); SF=prep('b2/saddlef.png',2); RNG=np.random.default_rng(2); ST=RNG.random((46,4)); AX=np.array([.50,-.866]); PX=np.array([.866,.50])
    def air(img,t,a,cx,cy,wd):
        o=np.zeros((H//2,W//2,3),np.uint8)
        for x,v,p,z in ST:
            s=((p+t*(.55+.5*v))%1)*1700-850; c0=np.array([cx,cy])+PX*((x-.5)*wd)+AX*s; c1=c0+AX*(90+120*z); cv2.line(o,tuple(int(k/2) for k in c0),tuple(int(k/2) for k in c1),(255,235,200),2,cv2.LINE_AA)
        o=cv2.resize(cv2.GaussianBlur(o,(0,0),1.2),(W,H)).astype(np.float32); img+=o*.8*a
    def fx(img,t):
        over(img,shadow,pose(shadow,540,1480,1.1),.8); a=.35*cl((t-1.7)/.4) if t<S2 else 1
        M=pose(M_,540,985+10*math.sin(t*2),.60*(1+.05*math.exp(-abs(t-S2-.1)*8)),2*math.sin(t*1.4),12*math.sin(t*1.2) if t<S2 else 5*math.sin(t)); over(img,M_,M)
        if t>=S2:
            u=cl((t-S2-.5)/.4); g=.6+.4*math.sin(t*6); pts=[(2*(x-2105)/290*840,2*(y-625)/290*840) for x,y in()] 
            for (x,y) in((790,420),(720,560),(640,700),(860,300)): X=cv2.perspectiveTransform(np.float32([[(x,y)]]),M)[0,0]; img+=glow(float(X[0]),float(X[1]),60)*np.array([60,230,200],np.float32)*.38*u*g
            air(img,t,.9*u,600,930,150)
        else: air(img,t,a,540,960,1500)
    FXD=dict(wind=[1.7,S2+.4,S2+2.2])
if ITEM=='grip':
    q=960/1600; M_=prep('b2/gripopen.png',1.4); C0=(60+(20+550)*q,479+(380+320)*q,q/1.4); FD=crop(prep('b2/gripfold.png',2)); FD=cv2.rotate(FD,cv2.ROTATE_90_COUNTERCLOCKWISE); G12=crop(prep('b2/grip120.png',1)); F0=2.2; O1=S2+.55; O2=S2+1.75
    def fx(img,t):
        over(img,shadow,pose(shadow,540,1450,1.1),.8)
        if t<F0: flt(img,M_,t,540,980,.58)
        elif t<O1: e=back(cl((t-F0)/.3)); flt(img,FD,t,540+(8*math.sin(t*80) if t>O1-.25 else 0),970,.98*mixf(.7,1,e),30,8)
        elif t<O2: e=back(cl((t-O1)/.35)); flt(img,M_,t,540,980,.60*mixf(.6,1,e))
        else: u=t-O2; e=back(cl(u/.35)); over(img,G12,pose(G12,540,990,.70*mixf(.7,1,e),-14*math.exp(-u*3)+3*math.sin(t)))
        snap(img,t,F0); snap(img,t,O1)
    FXD=dict(click=[F0,O1],tick=[O2])
if ITEM=='mag':
    q=960/800; M_=prep('b2/magmain.png',1.4); C0=(60+480,479+480,q/1.4); HO=prep('b2/maghold.png',2); PN=prep('b2/magph.png',2); MP=crop(prep('b2/magphone.png',1.3)); FO=crop(prep('b2/magfold.png',2.2)); CT=[(2.05,'3'),(2.85,'2'),(3.35,'1')]; HOP=4.12; P1,P2=S2+1.6,S2+3.15
    CN=[lines([(n,head(330),ACC),(' ',head(40),wh)],w=700,h=560,gap=300) for _,n in CT]
    def fx(img,t):
        if t<S2:
            e=back(cl((t-1.62)/.4)); up=eio(seg(t,HOP-.05,HOP+.1)); sq=1-.0*up; hx=1090-630*.62*sq; yk=mixf(1330+(9*math.sin(t*75) if t>HOP-.4 and t<HOP else 6*math.sin(t*3)),885,up); bob=14*math.exp(-max(0,t-HOP)*6)*math.sin((t-HOP)*40) if t>HOP else 0
            over(img,PN,pose(PN,450,yk+bob,.62*e)); over(img,HO,pose(HO,hx+(1-cl(e))*500,820+bob,.62))
            if t<HOP and t>2: 
                for j in range(5): x=330+j*55; o=.35+.3*math.sin(t*14+j); cv2.line(img,(x,930),(x,int(yk-90)),(255,220,170),3,cv2.LINE_AA) if (int(t*12)+j)%2 else None
            for (x,_),l in zip(CT,CN):
                if x<=t<x+.62: u=(t-x)/.62; over(img,l,pose(l,540,1090,mixf(1.5,.9,eo(cl(u*3)))),1-seg(u,.7,1))
            snap(img,t,HOP+.08)
        elif t<P2:
            over(img,shadow,pose(shadow,540,1480,1.1),.8); a=360*eio(seg(t,P1,P1+1.5)); over(img,MP,pose(MP,540,970+10*math.sin(t*2),.80*(1-.18*math.sin(math.pi*seg(t,P1,P1+1.5))),a+3*math.sin(t*1.3)))
        else: e=back(cl((t-P2)/.35)); over(img,shadow,pose(shadow,540,1280,1),.8); flt(img,FO,t,540,980,.92*mixf(1.35,1,e)); snap(img,t,P2)
    FXD=dict(tick=[x for x,_ in CT],click=[HOP+.05,P2])

if ITEM=='bag':
    q=985/800; M_=prep('b2/bagmain.png',1.6); C0=(47.5+400*q,479+400*q,q/1.6); OP=prep('b2/bagopen.png',1.6); a_=cv2.imread('b2/bagraw.png',-1); a_[...,3]=np.where(a_[...,3]>128,a_[...,3],0); cv2.imwrite('b2/bagr2.png',a_); BR=prep('b2/bagr2.png',1.6)
    g_=a_[...,:3].astype(np.float32); v_=g_.min(2)*cv2.erode((a_[...,3]>200).astype('u1'),np.ones((17,17))); v_[372:422,196:450]=0; v_[:,606:]=0; v_[190:560,560:]=np.where(np.arange(240)[None]>110,0,v_[190:560,560:]); rf=cv2.resize(np.clip((v_-105)/60,0,1),None,fx=1.6,fy=1.6); RF=np.dstack([rf*235,rf*250,rf*255,rf*255]).astype(np.float32); hb=cv2.GaussianBlur(rf,(0,0),9); HB=np.dstack([hb*200,hb*225,hb*230,hb*0]).astype(np.float32); IN_=2.6; NT=S2+2.75
    yy4=np.mgrid[0:H,0:W][1].astype(np.float32)
    def addl(img,l,M,k): w=cv2.warpPerspective(l,M,(W,H)); img+=w[...,:3]*k
    def fx(img,t):
        if t<NT-.25:
            e=back(cl((t-IN_)/.35)); over(img,shadow,pose(shadow,540,1400,1.3),.8)
            if t<IN_: flt(img,M_,t,540,1010+(8*math.sin(t*70) if t>IN_-.25 else 0),.74)
            else: flt(img,OP,t,540,960,.74*mixf(.75,1,e))
            snap(img,t,IN_)
        else:
            n=eio(cl((t-NT+.25)/.5)); img*=mixf(1,.13,n); M=pose(BR,555,960+10*math.sin(t*2),.80,-4+3*math.sin(t*1.3),12*math.sin(t*1.1)); d=BR.copy(); d[...,:3]*=mixf(1,.20,n); over(img,d,M)
            x=mixf(-500,1600,((t-NT)*.62)%1); L=np.exp(-((yy4-x)/250)**2)[...,None]; w=cv2.warpPerspective(RF,M,(W,H))[...,:3]; h=cv2.warpPerspective(HB,M,(W,H))[...,:3]; img+=(w*1.0+h*1.1)*(L*1.0+.22)*n; img+=L*np.array([26,30,30],np.float32)*n
    FXD=dict(click=[IN_],warm=[NT-.2])
if ITEM=='mtool':
    q=.985/.8; t1=cv2.imread('bk/t1.png',-1); t1[:120,:240,3]=0; t1[...,3]=np.clip(t1[...,3].astype(np.float32)*1.9-25,0,255); cv2.imwrite('b2/t1.png',t1); M_=prep('b2/t1.png',1.6); T5=prep('bk/t5.png',1.6); T4=prep('bk/t4.png',1.6); C0=(47.5+400*q,479+430*q,q/1.6); PT=[(697,235),(150,225),(440,225)]; LB=[('6 מפתחות אלן',800,1430,S2+.4),('2 מברגים',250,1430,S2+1.25),('3 ראשי בוקס',540,640,S2+2.0)]; PL=[pill(x[0],56) for x in LB]
    def fx(img,t):
        over(img,shadow,pose(shadow,540,1330,1.1),.85)
        if t<S2: x=eo(seg(t,1.62,2.5)); u=t-1.62; over(img,T5,pose(T5,540,1000+14*math.sin(u*2.4),mixf(1.35,.84,x),(1-x)*-200+4*math.sin(u*1.6)*x,16*math.sin(u*1.5)*x,8*math.sin(u*1.2)*x))
        else:
            u=t-S2; M=pose(T4,540,1030+10*math.sin(u*2.2),mixf(.45,.83,back(cl(u/.35))),2.5*math.sin(u*1.4),7*math.sin(u*1.5)); over(img,T4,M)
            for (tx,lx,ly,t0),pl,pt in zip(LB,PL,PT):
                a=seg(t,t0,t0+.15)
                if a>0: k=cv2.perspectiveTransform(np.float32([[[pt[0]*1.6,pt[1]*1.6]]]),M)[0,0]; e=eo(seg(t,t0,t0+.3)); o=img.copy(); p0=(int(k[0]),int(k[1])); cv2.line(o,p0,(int(mixf(k[0],lx,e)),int(mixf(k[1],ly,e))),ACC[::-1],7,cv2.LINE_AA); cv2.circle(o,p0,15,ACC[::-1],-1,cv2.LINE_AA); img[:]=img*(1-a)+o*a; over(img,pl,pose(pl,lx,ly,mixf(.4,1,back(seg(t,t0+.1,t0+.42)))),a)
    FXD=dict(tick=[x[3] for x in LB],click=[S2])
if ITEM=='selfie':
    q=960/800; TR_=prep('b2/tripod.png',1); M_=TR_; C0=(60+236*q,479+371.5*q,.392); FD=prep('b2/stickf.png',1.5); RM=prep('b2/remote.png',2.4); FO_=2.35; TA=S2+.62; CK=S2+3.75
    LEG=TR_.copy(); LEG[:1130]=0
    def fx(img,t):
        if t<FO_: over(img,shadow,pose(shadow,540,1560,1.1),.7); flt(img,TR_,t,560,1010,.70,12,1.5)
        elif t<TA:
            dy=mixf(0,1,seg(t,S2+.25,TA)**2) if t>S2+.25 else 0; e=back(cl((t-FO_)/.3)); u=1-dy; over(img,shadow,pose(shadow,540,1530,.6),.7); over(img,FD,pose(FD,540,980+10*math.sin(t*2)*u+dy*255-60*math.sin(math.pi*seg(t,S2,S2+.3)),.66*mixf(.7,1,e),6*math.sin(t*1.8)*u,25*math.sin(t*1.5)*u))
        else:
            u=t-TA; g=eo(cl(u/.55)); e=back(cl(u/.3)); H0=1500; b=1560
            for j in range(2):
                p=(u-j*.12)/.6
                if 0<p<1: o=img.copy(); cv2.ellipse(o,(540,1530),(int(120+460*eo(p)),int(26+90*eo(p))),0,0,360,ACC[::-1],int(14*(1-p))+2,cv2.LINE_AA); img[:]=img*p+o*(1-p)
            s=.70; M=np.float32([[s*mixf(.35,1,e),0,560-(TR_.shape[1]/2)*s*mixf(.35,1,e)],[0,s*mixf(.42,1,g),b-1490*s*mixf(.42,1,g)],[0,0,1]]); over(img,shadow,pose(shadow,540,1560,1.1),.7); over(img,TR_,M)
            r=cl((t-CK+1.0)/.35)
            if r>0: pr=max(0,1-abs(t-CK)/.12); over(img,RM,pose(RM,mixf(1250,840,back(r)),1130+8*math.sin(t*2.3),.62*(1-.12*pr),4*math.sin(t*2)));
            if CK-.25<t<CK+.15:
                for j in range(3): p=((t-CK+.25)*2.4-j*.25); (cv2.circle(img,(790,1080),int(30+190*p),ACC[::-1],6,cv2.LINE_AA) if 0<p<1 else None)
            f=math.exp(-max(0,t-CK)*5)*(t>=CK)
            if f>.02: img+=(255-img)*.85*f
        snap(img,t,FO_); snap(img,t,TA)
    FXD=dict(click=[FO_],shut=[CK],thud=[TA])
main_=M_; SS=dict(bell=.62,light=.56,sensor=.5,strap=.8,vest=.64,vestc=.64,rat=.72,pump=.6,cage=.7,saddle=.6,grip=.58,mag=.8,bag=.74,mtool=.9,selfie=.7)[ITEM]
def scene(t):
    if t>=TE:
        u=t-TE; img=blurp.copy(); q=700/max(M_.shape[:2]); over(img,M_,pose(M_,540,560+14*math.sin(u*2.2),q*mixf(.5,1,back(cl(u/.45))),-3+3*math.sin(u*1.5),12*math.sin(u*1.7)),cl(u/.2)); over(img,T3,pose(T3,540,1240,mixf(.7,1,back(cl((u-.15)/.4)))),cl((u-.15)/.2)); return img
    k=K(t); pg=page(t); dk=k if ITEM=='light' else 0
    if k<.001: img=pg.copy()
    else:
        img=BG.copy(); tilt(img,pg,k,t,mixf(1,.16 if ITEM in('cage','selfie') and t>(S2-.1 if ITEM=='cage' else 1.7) and t<TB else .42,k))
        if ITEM=='light': fx.raw=img*(1/.42 if k>.99 else 1/mixf(1,.42,k)); img=img*mixf(1,.22,dk)
    ring(img,540,1000,seg(t,.86,1.3))
    if TP<=t<TR:
        if ITEM=='sensor' and (t<1.62 or t>=TB):
            z=eio(seg(t,TP,1.62)) if t<1.62 else 1-eio(seg(t,TB,TR)); over(img,Mb,pose(Mb,mixf(C1[0],900,z),mixf(C1[1],700,z),mixf(C1[2],.2,z),20*z),1-z); over(img,M_,pose(M_,mixf(C0[0],540,z),mixf(C0[1],980,z)-120*math.sin(math.pi*z),mixf(C0[2],.5+.4*math.sin(z*math.pi),z),-10*z))
        elif not leap(img,M_,C0,t,SS,930 if ITEM=='bell' else 960): fx(img,t)
        if ITEM in('vest','vestc'): frost(img,t)
    f=max(1-abs(t-S2)/.08,(1-abs(t-1.62)/.08)*.6 if ITEM!='light' else 0,0)
    if f>0: img+=(255-img)*.4*f
    pop(img,T1,t,1.85,S2-.2,540,380); pop(img,T2,t,S2+.05,TB-.1,540,370); labels(img,t)
    if t>=TR: d=cl((t-TR)/.25); img*=1-.45*d; over(img,CTA,pose(CTA,540,1000,mixf(.5,1,back(cl((t-TR)/.4)))),cl((t-TR)/.12))
    return img
def frame(n):
    t=n/FPS; img=sum(scene(t+j/FPS/4*.7) for j in range(4))/4 if (TP<=t<1.62 or TB<=t<TR) else scene(t)
    if 1.6<t<TB or t>TE: over(img,R.AI,pose(R.AI,170,1880,1),.8)
    return np.clip(img,0,255).astype(np.uint8)
if MD=='test':
    ts=[.3,.95,1.35,1.8,2.1,2.8,3.6,S2+.3,S2+1.3,S2+2.4,TB-.3,TB+.3,TR+.5,TE+.8] if not ARG else [float(x) for x in ARG.split(',')]
    fs=[cv2.resize(frame(int(x*30)),(290,516),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite(f'sh_{ITEM}.jpg',np.vstack([np.hstack(fs[i:i+7]) for i in range(0,len(fs)-6,7)]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {ITEM}_v.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(TOT*FPS)): p.stdin.write(frame(n)[...,::-1].tobytes())
    p.stdin.close(); p.wait(); json.dump(dict(S=[S1,S2,S3,S4],TOT=int(TOT*FPS)/FPS,w=WF,TB=TB,TE=TE,FX=FXD),open(f'{ITEM}.json','w'))
