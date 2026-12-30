import cv2,numpy as np,subprocess,sys,math,json
sys.path.insert(0,'/home/claude/brand/photo')
from PIL import Image,ImageDraw,ImageFilter
from kit import head,body,KIT
W,H,FPS=1080,1920,30; TOT=16.5
N=KIT['night']; FIRE=KIT['fire']; wh=(255,255,255); NB=np.array(N[::-1],np.float32)
z=np.load('L.npz'); L={k:z[k].astype(np.float32) for k in z}
cl=lambda x:min(1.,max(0.,x)); seg=lambda t,a,b:cl((t-a)/(b-a)); eo=lambda x:1-(1-x)**3; eio=lambda x:x*x*(3-2*x); mix=lambda a,b,x:a+(b-a)*x
back=lambda x:1+2.7*(x-1)**3+1.7*(x-1)**2
def over(dst,src,M,op=1.):
    h,w=src.shape[:2]; c=cv2.perspectiveTransform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),np.float64(M))[0]
    x0,y0=np.floor(c.min(0)).astype(int)-1; x1,y1=np.ceil(c.max(0)).astype(int)+2; x0,y0,x1,y1=max(0,x0),max(0,y0),min(dst.shape[1],x1),min(dst.shape[0],y1)
    if x1<=x0 or y1<=y0 or op<=0: return
    s=math.hypot(M[0][0],M[1][0])
    while s<.5: src=cv2.resize(src,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); M=np.float64(M)@np.diag([2,2,1.]); s*=2
    q=cv2.warpPerspective(src,np.float64([[1,0,-x0],[0,1,-y0],[0,0,1]])@M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)*op
    r=dst[y0:y1,x0:x1]; r*=1-q[...,3:]/255; r+=q
def P(src,cx,cy,s,rot=0,ax=None,ay=None,sx=1):
    h,w=src.shape[:2]; ax=w/2 if ax is None else ax; ay=h/2 if ay is None else ay; a=math.radians(rot); c,n=math.cos(a)*s,math.sin(a)*s
    return np.array([[c*sx,-n,cx-c*sx*ax+n*ay],[n*sx,c,cy-n*sx*ax-c*ay],[0,0,1.]])
# ---- הדף: רצועת "צילום בטלפון" ואחריה "תאורה"
ph=cv2.imread('phone.png'); li=cv2.imread('lighting.png'); hdA,hdB=ph[:338].copy(),li[:338].copy()
YT,YL=15761,1135; TOP=600         # גובה התמונה על המסך בפתיחה
def wipe(img,y,boxes):
    for a,b,c,d in boxes: img[y+int(b*1.2):y+int(d*1.2),60+int(a*1.2):60+int(c*1.2)]=255
A0=ph[YT-TOP:YT+2700].copy(); A1=A0.copy(); wipe(A0,TOP,[(45,205,105,495)]); 
wipe(A1,TOP,[(45,205,105,495)])
B0=li[YL-700:YL+5000].copy(); wipe(B0,700,[(505,330,725,665)]); B1=B0.copy(); wipe(B1,700,[(130,105,290,540),(285,105,372,235)])
# המוצר השני בתמונת התאורה נשאר; מחזירים אותו אחרי המחיקה
keep=B0[700+int(235*1.2):700+int(665*1.2),60+int(290*1.2):60+int(505*1.2)].copy(); B1[700+int(235*1.2):700+int(665*1.2),60+int(290*1.2):60+int(505*1.2)]=keep
top=B0[700+int(232*1.2):700+int(306*1.2),60+int(288*1.2):60+int(525*1.2)].copy(); B1[700+int(232*1.2):700+int(306*1.2),60+int(288*1.2):60+int(525*1.2)]=top
wipe(B1,700,[(280,355,342,462),(280,460,318,540)]); J=len(A0); SP={(a,b):np.vstack([x,y]) for a,x in((0,A0),(1,A1)) for b,y in((0,B0),(1,B1))}
YB=J+700-560                       # גלילה שבה כרטיס התאורה מולנו
def scroll(t):
    y=mix(0,170,eio(seg(t,3.5,6.8)))
    y=mix(y,YB,eio(seg(t,7.0,7.95))); y+=mix(0,1360*2+200,eio(seg(t,10.6,12.9)))
    return y
def view(t):
    s=SP[(1,1 if t>=8.0 else 0)]; y=scroll(t); v=abs(scroll(t+.02)-scroll(t-.02))/.04/FPS
    i=int(y); p=s[i:i+H].astype(np.float32)
    if v>12: k=int(min(v*.6,160)); p=cv2.blur(p,(1,k))
    hd=hdA if y<J-900 else hdB; p[:338]=hd; return p
def rmask(h,w,r):
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=255); return np.array(m).astype(np.float32)
RM=rmask(H,W,46)
yy,xx=np.mgrid[0:H:4,0:W:4].astype(np.float32)
def glow(cx,cy,rx,ry): return cv2.resize(np.exp(-((xx-cx)**2/(2*rx*rx)+(yy-cy)**2/(2*ry*ry))),(W,H))[...,None]
FL=1560
bg0=np.zeros((H,W,3),np.float32)+NB*.55; bg0+=glow(540,800,520,700)*np.array([52,34,24],np.float32)
g=np.clip((np.arange(H)-FL)/(H-FL),0,1)[:,None,None]; fm=(np.arange(H)>=FL)[:,None,None]*1.
FLOOR=np.zeros((H,W,3),np.float32)+NB*.75; FLOOR=FLOOR*(1+.9*g)
# ---- טקסט
def pil(im): return (lambda a:np.dstack([a[...,2]*(a[...,3]/255),a[...,1]*(a[...,3]/255),a[...,0]*(a[...,3]/255),a[...,3]]))(np.array(im).astype(np.float32))
def text(rows,gap=128,plate=False):
    w,h=1080,len(rows)*gap+110; im=Image.new('RGBA',(w,h),(0,0,0,0)); sh=Image.new('RGBA',(w,h),(0,0,0,0)); d,s=ImageDraw.Draw(im),ImageDraw.Draw(sh); y0=55+gap/2
    if plate:
        x=max(d.textlength(t,font=f,direction='rtl',language='he') for t,f,c in rows)/2+56; s.rounded_rectangle([w/2-x,26,w/2+x,h-14],54,fill=(0,0,0,150))
    else:
        for i,(t,f,c) in enumerate(rows): s.text((w/2,y0+i*gap+5),t,font=f,fill=(0,0,0,255),anchor='mm',direction='rtl',language='he',stroke_width=8,stroke_fill=(0,0,0,170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    if plate: d.rounded_rectangle([w/2-x,18,w/2+x,h-24],54,fill=N+(255,))
    for i,(t,f,c) in enumerate(rows): d.text((w/2,y0+i*gap-(4 if plate else 0)),t,font=f,fill=c,anchor='mm',direction='rtl',language='he')
    return pil(im)
T0=text([('הפעם גם אתם',head(116),wh),('בתמונה!',head(130),FIRE)],132,True)
T=[(2.05,3.45,text([('חצובה',head(120),wh),('שנפתחת לבד',head(120),FIRE)])),
   (3.5,4.95,text([('הטלפון נצמד',head(112),wh),('במגנט',head(130),FIRE)])),
   (5.0,6.95,text([('מצלמים מרחוק',head(112),wh),('עם השלט',head(124),FIRE)])),
   (7.45,8.95,text([('ובחושך?',head(150),wh)],150)),
   (9.0,10.65,text([('מדליקים אור',head(118),wh),('חם או קר',head(124),FIRE)])),
   (10.95,12.95,text([('ויש עוד המון',head(118),wh),('בחנות',head(130),FIRE)]))]
E1=text([('הכול מחכה לכם',head(118),wh),('בחנות',head(140),FIRE)],136)
E2=text([('אהבתם? תעקבו אחרינו',body(62),wh),('לעוד תוכן מעניין',body(62),wh)],78)
def urlbar():
    im=Image.new('RGBA',(1080,200),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([70,30,1010,170],70,fill=FIRE); d.text((540,99),'myripo.com/photo-store',font=head(62),fill=N,anchor='mm'); return pil(im)
URL=urlbar()
# ---- חצובה. קנה מידה למקור: 2 פיקסלים לנקודה, מקור (200,200)
def sx(x,y): return ((x-200)*2,(y-200)*2)
piv={'legL':(616,1254),'legF':(652,1258),'legR':(708,1252),'legB':(704,1268)}
fold={'legL':-52,'legF':-24,'legR':50,'legB':27}
segtop=[535,590,645,692,735,787,848,933]
def tripod(dst,cx,fy,S,o,e,phone=None,flash=0):
    """o פתיחת רגליים 0-1, e התארכות 0-1; (cx,fy) = מרכז העמוד על הרצפה"""
    B=np.array([[S/2,0,cx-(668-200)*S],[0,S/2,fy-(1548-200)*S+ (1-o)*-150*S],[0,0,1.]])
    if o<.999:
        for n in('legB','legL','legR'):
            x,y=sx(*piv[n]); over(dst,L[n],B@P(L[n],x,y,1,fold[n]*(1-o),x,y))
        over(dst,L['hub'],B)
    dy=[]
    for i in range(8):
        k=eio(cl(e*2.2-(7-i)*.17)); dy.append(k)
    off=[0]*8
    lo=1235-933; off[7]=lo*(1-dy[7])*.93
    for i in range(6,-1,-1): off[i]=off[i+1]+(segtop[i+1]-segtop[i])*(1-dy[i])*.94
    if e<.999:
        for i in range(8): over(dst,L[f'seg{i}'],B@np.array([[1,0,0],[0,1,off[i]*2],[0,0,1.]]))
    if o<.999:
        n='legF'; x,y=sx(*piv[n]); over(dst,L[n],B@P(L[n],x,y,1,fold[n]*(1-o),x,y))
        if e<.999: over(dst,L['hub'][:2090],B)
    else:
        over(dst,L['full'][2060:] if e<.999 else L['full'],B@np.array([[1,0,0],[0,1,2060. if e<.999 else 0],[0,0,1]]))
    HM=B@np.array([[1,0,0],[0,1,off[0]*2],[0,0,1.]]); over(dst,L['head'],HM)
    if phone is not None:
        dx,dyy,s,r,op=phone; X,Y=sx(680,268); c=HM@np.array([X,Y,1]); over(dst,L['phone'],P(L['phone'],c[0]+dx,c[1]+dyy,S/5*s,r),op)
        if flash>0: gl=glow(c[0],c[1]-60*S,240,300)*flash*230; dst[...,:3]+=gl; dst[...,3:]=np.maximum(dst[...,3:],np.minimum(gl.max(2,keepdims=True),255)*.0)
def temp(t): # BGR
    c,w,m=np.array([255,236,214.]),np.array([120,185,255.]),np.array([225,240,255.])
    x=m+(w-m)*eio(seg(t,9.5,9.62)); x=x+(c-x)*eio(seg(t,10.0,10.12)); return (x+(m-x)*eio(seg(t,10.5,10.7))).astype(np.float32)
def light_on(t):
    if t<9: return 0.
    return 1. if t>9.16 else (.8 if t<9.05 else .25)
def scene(t):
    end=eio(seg(t,12.95,13.4)); lit=light_on(t); k=eio(seg(t,1.0,1.7))           # דף מתרחק והופך לקיר
    if t<1.0:
        img=np.zeros((H,W,4),np.float32); img[...,:3]=A0[:H]; img[:338,:,:3]=hdA; img[...,3]=255
        a=eio(seg(t,.35,1.0)); w=a*math.sin(t*75)*5; sc=1+.55*a; h,wd=L['stick'].shape[:2]; s=.15
        x,y=60+75*1.2,TOP+349*1.2
        sh=L['stick'].copy(); sh[...,:3]=0; over(img,cv2.GaussianBlur(sh[::4,::4],(0,0),6),P(sh[::4,::4],x+18*a,y+22*a,s*sc*4,w),.45*a)
        over(img,L['stick'],P(L['stick'],x+10*a,y-14*a,s*sc,w)); over(img,T0,P(T0,540,470+(8*math.sin(t*6))*0,1.0)); return img[...,:3]
    # עוצמת התאורה על הקיר
    dim=mix(1,.5,k); dim=mix(dim,.17,eio(seg(t,7.2,8.0)))
    LX,LY=mix(812,790,end),mix(1000,1330,end)
    img=bg0.copy()*mix(1,.35,seg(t,7.2,8.)*(1-lit*.6)); fl=FLOOR*mix(1,.4,seg(t,7.2,8.)*(1-lit*.7))
    img=img*(1-fm)+fl*fm
    lightmap=np.full((1,1,3),dim,np.float32)
    if lit: c=temp(t)/255.; lightmap=dim+lit*(glow(LX,LY-120,430,560)*.72+glow(LX,LY-120,1000,1200)*.28)*c*(1-.72*end)*(1-.5*glow(540,400,430,120))
    pg=view(t); wall=np.dstack([pg*(RM[...,None]/255),RM]) if k>0 else None
    s=mix(1,.84,k); cy=mix(960,FL-H*.84/2+95,k)
    lay=np.zeros((H,W,4),np.float32); over(lay,wall,P(wall,540,cy,s)); 
    lay[...,:3]*=lightmap
    kf=np.where((np.arange(H)>=FL)[:,None,None],1-k,1.); lay*=kf      # הרצפה מכסה את תחתית הדף
    img=img*(1-lay[...,3:]/255)+lay[...,:3]
    if k>0.05: # השתקפות
        rf=lay[FL-(H-FL):FL][::-1]; fade=np.clip(1-np.arange(H-FL)/260,0,1)[:,None,None]**1.5*.22*k; img[FL:]+=cv2.GaussianBlur(rf[...,:3],(0,0),9)*fade
    if lit: img+=fm*glow(LX-120,FL+120,420,130)*temp(t)*.16*lit
    # ---- מוצרים
    pr=np.zeros((H,W,4),np.float32); fy=1765; S=mix(.82,.5,end)
    TX=mix(540,432,eio(seg(t,4.75,5.15))); 
    x0,y0=60+75*1.2+10,TOP+349*1.2-14
    if t<2.0:
        q=seg(t,1.0,2.0); st=L['stick']
        zz=math.sin(math.pi*min(1,q*1.02)); xx_=mix(x0,540,eio(cl(q*1.15))); yy_=mix(y0,1262,q*q)-330*zz*(1-q*.25); sz=mix(.232,.42,q)+.85*zz**1.4
        over(pr,st,P(st,xx_,yy_,sz,-360*eio(q)))
    else:
        o=eio(seg(t,2.08,2.56)); e=seg(t,2.5,3.12)
        sq=1+.04*math.sin(seg(t,2.56,2.9)*math.pi*2)*(1-seg(t,2.56,2.9))
        ph_=None
        if t>3.05:
            q=eo(seg(t,3.05,3.5)); u=seg(t,3.5,3.8); ph_=((1-q)*560,-(1-q)*420,1+(1-q)*1.3+.06*math.sin(u*math.pi)*(1-u),(1-q)*50+2.2*math.sin(u*9)*(1-u),cl((t-3.05)/.08))
        fla=max(0,1-abs(t-6.03)/.10)
        tripod(pr,TX,fy,S*sq,o,e,ph_,fla)
        if t<2.22: over(pr,L['stick'],P(L['stick'],540,1262,.42,0),1-seg(t,2.04,2.2))
    if 4.95<t<7.6:   # שלט
        q=back(seg(t,5.0,5.4)); d=eio(seg(t,7.0,7.5)); pr_=max(0,1-abs(t-6.0)/.09)
        over(pr,L['remote'],P(L['remote'],mix(TX+90,800,q)+400*d,mix(1240,1130,q)+10*math.sin(t*3),mix(.25,.92,q)*(1-.07*pr_),mix(-60,8,q)+3*math.sin(t*2)),1-d)
    if t>=8.0:       # תאורה קופצת מהכרטיס שלה
        q=seg(t,8.0,8.85); zz=math.sin(math.pi*q); lt=L['light']; sx0,sy0=540+(60+252*1.2-540)*.84,cy+(560+322*1.2-960)*.84
        x=mix(sx0,LX,eio(q)); y=mix(sy0,LY,eio(q))-230*zz; s_=(mix(.336,.60,eio(q))+.42*zz**1.4)*mix(1,.66,end); r=-367*eio(q)+(6*math.sin((t-8.85)*2) if q>=1 else 0); y+=10*math.sin((t-8.85)*2.6) if q>=1 else 0
        p=lt.copy() if False else lt
        dk=mix(.95,1.,lit)
        p=np.dstack([p[...,:3]*dk,p[...,3]]).astype(np.float32); 
        bar=np.zeros(p.shape[:2],np.float32); cv2.rectangle(bar,(66,54),(668,190),1,-1); 
        if lit<1: p[:215,:,:3]*=1-.35*(1-lit)
        else: p[...,:3]=p[...,:3]*(1-bar[...,None]*.9)+bar[...,None]*.9*np.minimum(temp(t)*1.1,255)*(p[...,3:]/255)
        M=P(p,x,y,s_,r); over(pr,p,M)
        bp=M@np.array([367,122,1]); 
    # הברקה וצל על הקיר
    a=cv2.resize(pr[...,3],(W//4,H//4),interpolation=cv2.INTER_AREA); dx,dy_=(28,30) if not lit else (-46,34)
    a=cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,dx/4],[0,1,dy_/4]]),(W//4,H//4)),(0,0),7); a=cv2.resize(a,(W,H))[...,None]/255*.6; img*=1-a*np.where((np.arange(H)<FL)[:,None,None],1,.25)
    if t>1.7: e_=glow(TX if t>=2 else 540,fy-6,230*seg(t,1.7,2.4),16)*.65; img*=1-e_
    if t>7.2: # המוצרים מחשיכים יחד עם הסביבה
        d=eio(seg(t,7.2,8.)); amb=1-.2*d*(1-lit); keep_=pr[...,:3]*amb
        if lit: keep_=pr[...,:3]*.72+pr[...,:3]*(glow(LX,LY-120,360,520)*.7)*(temp(t)/255)+pr[...,3:]/255*glow(LX-150,LY-60,220,420)*10
        pr=np.dstack([keep_,pr[...,3]])
    else: pr[...,:3]=np.minimum(pr[...,:3]*1.12+pr[...,3:]*.02,255)
    img=img*(1-pr[...,3:]/255)+pr[...,:3]
    if lit: img+=lit*temp(t)*(glow(bp[0],bp[1],150,70)*.75+glow(bp[0],bp[1],380,260)*.20)
    f=max(0,1-abs(t-6.03)/.10)*.75+max(0,1-abs(t-9.02)/.06)*.35+max(0,1-abs(t-3.5)/.05)*.12; img+=(255-img)*f
    if 1.0<=t<1.25: over_=np.dstack([img,np.full((H,W),255,np.float32)]); over(over_,T0,P(T0,540,470-seg(t,1.,1.25)*420,1),1-seg(t,1.05,1.25)); img=over_[...,:3]
    im4=np.dstack([img,np.full((H,W),255,np.float32)])
    for a_,b_,tx in T:
        if a_<t<b_: u=seg(t,a_,a_+.3); over(im4,tx,P(tx,540,388,mix(.62,1,back(u))),seg(t,a_,a_+.1)*(1-seg(t,b_-.12,b_)))
    if end>0:
        im4[...,:3]*=1-.5*end*(1-seg(np.arange(1),0,1) if False else 1)*np.clip((1230-np.arange(H))/160,0,1)[:,None,None]
        u=t-13.0
        over(im4,E1,P(E1,540,520,mix(.7,1,back(seg(u,.1,.5)))),seg(u,.1,.25)); over(im4,URL,P(URL,540,805,mix(.6,1,back(seg(u,.55,.95)))*(1+.02*math.sin(max(0,u-1)*2*math.pi))),seg(u,.55,.7)); over(im4,E2,P(E2,540,1010,1),seg(u,1.05,1.35))
    return im4[...,:3]
def frame(n):
    t=n/FPS+1e-4
    if 1.0<=t<3.5 or 4.95<=t<5.4 or 8.0<=t<8.85:
        K=10 if t<2 or t>=8 else 5; img=sum(scene(t+j/FPS/K*.55) for j in range(K))/K
    else: img=scene(t)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='test':
        fs=[cv2.resize(frame(round(float(x)*30)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[2].split(',')]; k=6; fs+=[np.zeros_like(fs[0])]*(-len(fs)%k)
        cv2.imwrite('sheet.jpg',np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)]))
    elif sys.argv[1]=='one': cv2.imwrite('one.png',frame(round(float(sys.argv[2])*30)))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {o}',shell=True,stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait()
