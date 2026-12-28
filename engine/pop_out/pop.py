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
 vest=dict(d='vest',b=BK,t1=['קר בחוץ?','חמים בפנים'],t2=['5 משטחי חימום','3 עוצמות חום'],w='ערמון',wf='armon',lab=[('לחיצה אחת',790,1560),('סוללה ניידת USB',330,1560)]))
c=CFG[ITEM]; ACC,INK=c['b']['acc'],c['b']['ink']; D=c['d']
NP='reel-photo-hot-' if ITEM=='strap' else 'reel-bike-hot-'
v1,v2,v3,v4=dur(NP+f'{ITEM}-1'),dur(NP+f'{ITEM}-2'),dur(f'reel-bike-hot-word-{c["wf"]}'),dur('reel-bike-hot-follow')
S1=.1; S2=max(4.2,S1+v1+.2); S3=S2+v2+.35; S4=S3+v3+.12; TOT=S4+v4+.1; TP,TB,TR,TE=1.12,S3-.75,S3-.05,S4-.05
if MD=='times': print(json.dumps(dict(S=[S1,S2,S3,S4],TOT=TOT,w=c['wf'],TB=TB,TE=TE))); sys.exit()
sc=[cv2.imread(f'{D}/sc/{k:02d}.png') for k in range(25)]; full=sc[24]; empty=cv2.imread(f'{D}/sc/empty.png')
BG=np.ones((H,W,3),np.float32)*np.array(INK[::-1],np.float32)+glow(540,950,460)*np.array(c['b']['bg'],np.float32)*.9
def prep(f,s=2):
    p=R.pm(cv2.imread(f,-1)); p=np.clip(cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC),0,255); b=cv2.GaussianBlur(p[...,:3],(0,0),2); p[...,:3]=np.minimum(np.clip(p[...,:3]+.4*(p[...,:3]-b),0,255),p[...,3:]); return p
def pill(t,size=56):
    f=head(size); w=int(ImageDraw.Draw(Image.new('L',(9,9))).textlength(t,font=f,direction='rtl',language='he'))+90; im=Image.new('RGBA',(w+60,190),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([30,44,w+30,164],60,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im); d.rounded_rectangle([30,30,w+30,150],60,fill=wh,outline=ACC,width=7); d.text((w/2+30,90),t,font=f,fill=INK,anchor='mm',direction='rtl',language='he'); return pil(im)
def ctacard():
    im=Image.new('RGBA',(1000,620),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([40,50,960,540],60,fill=(0,0,0,190)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); d=ImageDraw.Draw(im); d.rounded_rectangle([40,30,960,520],60,fill=INK,outline=ACC,width=8); d.polygon([(700,515),(790,515),(790,600)],fill=ACC)
    T=lambda y,t,f,co: d.text((500,y),t,font=f,fill=co,anchor='mm',direction='rtl',language='he')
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
    n=len(LAB); st=(TB-S2-first-.5)/n
    for i,(l,(tx,x,y)) in enumerate(zip(LAB,c['lab'])): pop(img,l,t,S2+first+i*st,TB-.1,x,y)
_y=1470
_w=[l.shape[1]-60 for l in LAB]
if len(LAB)>1 and (_w[0]+_w[1])/2+20>abs(c['lab'][0][1]-c['lab'][1][1]): c['lab']=[(x[0],540,1440+i*140) for i,x in enumerate(c['lab'])]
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
if ITEM=='vest':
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
main_=M_; SS=dict(bell=.62,light=.56,sensor=.5,strap=.8,vest=.64)[ITEM]
def scene(t):
    if t>=TE:
        u=t-TE; img=blurp.copy(); q=700/max(M_.shape[:2]); over(img,M_,pose(M_,540,560+14*math.sin(u*2.2),q*mixf(.5,1,back(cl(u/.45))),-3+3*math.sin(u*1.5),12*math.sin(u*1.7)),cl(u/.2)); over(img,T3,pose(T3,540,1240,mixf(.7,1,back(cl((u-.15)/.4)))),cl((u-.15)/.2)); return img
    k=K(t); pg=page(t); dk=k if ITEM=='light' else 0
    if k<.001: img=pg.copy()
    else:
        img=BG.copy(); tilt(img,pg,k,t,mixf(1,.42,k))
        if ITEM=='light': fx.raw=img*(1/.42 if k>.99 else 1/mixf(1,.42,k)); img=img*mixf(1,.22,dk)
    ring(img,540,1000,seg(t,.86,1.3))
    if TP<=t<TR:
        if ITEM=='sensor' and (t<1.62 or t>=TB):
            z=eio(seg(t,TP,1.62)) if t<1.62 else 1-eio(seg(t,TB,TR)); over(img,Mb,pose(Mb,mixf(C1[0],900,z),mixf(C1[1],700,z),mixf(C1[2],.2,z),20*z),1-z); over(img,M_,pose(M_,mixf(C0[0],540,z),mixf(C0[1],980,z)-120*math.sin(math.pi*z),mixf(C0[2],.5+.4*math.sin(z*math.pi),z),-10*z))
        elif not leap(img,M_,C0,t,SS,930 if ITEM=='bell' else 960): fx(img,t)
        if ITEM=='vest': frost(img,t)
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
    p.stdin.close(); p.wait(); json.dump(dict(S=[S1,S2,S3,S4],TOT=int(TOT*FPS)/FPS,w=c['wf'],TB=TB,TE=TE,FX=FXD),open(f'{ITEM}.json','w'))
