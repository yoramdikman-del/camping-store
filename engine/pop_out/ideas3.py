import sys,math,json,subprocess,cv2,numpy as np
import render as R
from render import over,pose,pil,lines,seg,eio,eo,back,mixf,cl,head,body,Image,ImageDraw,ImageFilter,glow
W,H,FPS=1080,1920,30; A_='/home/claude/voice-studio/audio/'; wh=(255,255,255); LIME=(200,230,60); WARM=(255,190,90); INK=(18,22,26); D='idea3/'
MODE,MD=sys.argv[1],sys.argv[2]
dur=lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',A_+f+'.mp3']))
RT=dict(direction='rtl',language='he')
def sim(cx,cy,s,X,Y,a=0):   # נקודה (cx,cy) במקור נוחתת ב-(X,Y), קנה מידה s, סיבוב a
    c,q=math.cos(a)*s,math.sin(a)*s; return np.float64([[c,-q,X-c*cx+q*cy],[q,c,Y-q*cx-c*cy],[0,0,1]])
def warp(im,M,border=cv2.BORDER_REFLECT_101): return cv2.warpAffine(im,M[:2],(W,H),flags=cv2.INTER_LINEAR if M[0,0]>.6 else cv2.INTER_AREA,borderMode=border)
def label(t,f,c,bg=None,px=34,py=18):
    d=ImageDraw.Draw(Image.new('L',(9,9))); w=int(d.textlength(t,font=f,**RT)); h=int(f.size*1.15); im=Image.new('RGBA',(w+2*px,h+2*py),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle([0,0,im.width-1,im.height-1],im.height//2,fill=bg)
    d.text((im.width/2,im.height/2),t,font=f,fill=c,anchor='mm',**RT); return pil(im)
def put(img,s,cx,cy,k=1,op=1):
    if op>0 and k>.01: over(img,s,pose(s,cx,cy,k),op)
def fbm(w,h,seed,o=6):
    r=np.random.default_rng(seed); a=np.zeros((h,w),np.float32)
    for i in range(o):
        n=2**(i+1); g=r.random((max(2,n*h//w+1),n),np.float32); g=np.hstack([g,g[:,:1]]); a+=cv2.resize(g,(w+max(1,w//n),h),interpolation=cv2.INTER_CUBIC)[:,:w]*.55**i
    a-=a.min(); return a/a.max()
if MODE=='mtn':
    V1,V2,V3,V4=('reel-bike-hot-mountain-1','reel-bike-hot-mountain-2','reel-bike-hot-mountain-3','reel-bike-hot-follow'); T1=dur(V1)+.5; T2=T1+1.7; T3=T2+dur(V2)+.35; T4=T3+dur(V3)+.3; TOT=T4+dur(V4)+.6
    a=cv2.imread('b2/saddle.png',-1); a=cv2.copyMakeBorder(a,260,40,60,260,cv2.BORDER_CONSTANT,value=(0,0,0,0)); ROT=11
    p=R.pm(a); Z=3.0; h0,w0=p.shape[:2]; M=np.vstack([cv2.getRotationMatrix2D((w0/2,h0/2),-ROT,1),[0,0,1]]); M=np.diag([Z,Z,1.])@M; SAD=np.clip(cv2.warpPerspective(p,M,(int(w0*Z),int(h0*Z)),flags=cv2.INTER_CUBIC),0,255); SAD[...,:3]=np.minimum(SAD[...,:3],SAD[...,3:])
    al=SAD[...,3]; hs,ws=al.shape; n,lb,st,_=cv2.connectedComponentsWithStats((al>120).astype(np.uint8)); k=1+st[1:,4].argmax(); SAD[cv2.dilate((lb==k).astype(np.uint8),np.ones((5,5)))==0]=0; al=SAD[...,3]
    xs=np.where((al>120).any(0))[0]; top=np.array([np.argmax(al[:,x]>120) for x in xs]).astype(float); pk=int(top.argmin()); 
    k=61; tp=np.convolve(np.pad(top,k//2,'edge'),np.ones(k)/k,'valid'); s0=int(np.argmax(tp<tp[0]-0)) ; X=xs[:pk+1].astype(float); Y=np.maximum(tp[:pk+1],top[:pk+1]-1)
    # מתחילים מהמקום שבו השיפוע כבר לא אנכי
    sl=np.gradient(cv2.GaussianBlur(Y.reshape(-1,1).astype(np.float32),(1,121),0).ravel()); i0=int(np.where(np.abs(sl)>.95)[0].max())+1; X,Y,sl=X[i0:],Y[i0:],sl[i0:]; L=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; PK=(X[-1],Y[-1])
    print('path',X[0],Y[0],PK,L[-1],SAD.shape)
    at=lambda s:(np.interp(s,L,X),np.interp(s,L,Y),math.atan(np.interp(s,L,sl)))
    def ld(f):
        q=cv2.imread(f,-1).astype(np.float32); g=q[...,:3].mean(2,keepdims=True); q[...,:3]=np.clip((g+(q[...,:3]-g)*1.35)*.92,0,255); return R.pm(q)
    SP=[[ld(f'{D}rid/{c}_{k:02d}.png') for k in range(12)] for c in range(4)]; CH=ld(D+'rid/cheer.png')
    fl=Image.new('RGBA',(300,420),(0,0,0,0)); d=ImageDraw.Draw(fl); d.rounded_rectangle([20,6,32,414],6,fill=(230,232,235,255)); d.polygon([(32,14),(280,80),(32,150)],fill=(255,110,40,255)); FL=pil(fl)
    RH=330; SC=RH/460*1.0   # גודל רוכב ביחידות האוכף
    bgi=cv2.imread(D+'W_snow.png') if __import__('os').path.exists(D+'W_snow.png') else cv2.imread(D+'t_snow.png'); bgi=cv2.resize(bgi,(2400,2400)); BGm=cv2.GaussianBlur(bgi[350:2000,300:2100],(0,0),16).astype(np.float32)
    N1,N2=fbm(1500,1000,4),fbm(1500,1000,9)
    ARR=T2-.55   # הרוכב הראשון מגיע לפסגה עם החשיפה
    GAP=[0,400,760,2000]; S0=L[-1]*.20; SPD=(L[-1]-S0)/ARR
    H1=lines([('מזהים את',head(124),wh),('ההר הזה?',head(136),LIME)],gap=142); H2=lines([('זה לא הר.',head(112),wh),('זה אוכף!',head(156),LIME)],h=460,gap=150)
    LB=[label('חריץ באמצע',body(52),INK,(255,255,255,245)),label('אף קצר',body(52),INK,(255,255,255,245))]
    C1=lines([('רוצים אותו?',head(92),wh),('כתבו בתגובה',head(92),wh)],gap=108); C2=label('זברה',head(130),INK,LIME+(255,),60,20); E1=lines([('אהבתם?',head(116),wh),('תעקבו אחרינו',head(92),LIME),('לעוד תוכן מעניין',head(92),LIME)],h=460,gap=124); DS=label('הדמיה',body(32),(235,240,245),(0,0,0,110),22,10)
    EV=dict(V=[(V1,.15),(V2,T2+.05),(V3,T3),(V4,T4)],TOT=TOT,pop=[T3+.4,T3+.75],tick=[],boom=[T2],whoosh=[T1+.1,T3-.1],mus=('drive','C-G-Am-F',114),mv=.11)
    def scene(t):
        lead=min(L[-1],S0+SPD*t); z0=.98; z1=1060/ws*1.02; r=eio(seg(t,T1,T2)); z=math.exp(mixf(math.log(z0+.05*math.sin(t*.5)),math.log(z1*(1+.03*seg(t,T2,TOT))),r))
        fx,fy,_=at(max(0,lead-200)); cx,cy=mixf(fx+20,ws*.425,r),mixf(fy-20,hs*.54,r); SX,SY=540,mixf(1130,1060,r); wob=(1-r)*3
        S_=sim(cx,cy,z,SX+wob*math.sin(t*2.1),SY+wob*math.sin(t*2.9+1)); b=.92+.16*r; img=warp(BGm,sim(900,800,(1.28-.12*r),540-t*6*(1-r),930)).astype(np.float32)
        op=1-.0*r
        cv=lambda q:(float(S_[0,0]*q[0]+S_[0,2]),float(S_[1,1]*q[1]+S_[1,2]))
        def cloud(N,dy,sc,a,dr,lo):
            m=warp(N,sim(750,500,sc,540+dr*t*30-300*0,dy),cv2.BORDER_REFLECT_101); yy=np.linspace(0,H,H,dtype=np.float32)[:,None]; g=np.clip((yy-(dy-320*lo))/(420*lo),0,1.6); q=np.clip((m*1.15+g-1.02)*1.7,0,1)*a; q=q[...,None]; v=np.clip(warp(N2 if N is N1 else N1,sim(750,500,sc*.8,540-dr*t*20,dy+90),cv2.BORDER_REFLECT_101)*1.9-.55,0,1)[...,None]; img[:]=img*(1-q)+(np.array([232,205,182],np.float32)*(1-v)+np.array([255,252,248],np.float32)*v)*q
        base=cv((ws*.47,hs*.93))[1]
        cloud(N2,mixf(1180,base-60,r),1.9,.75,-.25,1.2)
        fx2,fy2=cv(PK); fr=back(seg(t,T2-.25,T2+.25)); 
        if fr>0: k=RH*z*.0030*fr; over(img,FL,sim(26,410,k,fx2+RH*z*.30,fy2+8*z,.05+.03*math.sin(t*5)))
        # צל הרוכבים על האוכף
        over(img,SAD,S_)
        for i in (3,2,1,0):
            s=S0+SPD*t-GAP[i]; end=L[-1]-(0 if i==0 else [0,338,549,784][i]); mv=s<end; s=min(s,end)
            if s<-300: continue
            x,y,an=at(max(s,0)); x+=min(s,0)*.75; y-=min(s,0)*.66; X_,Y_=cv((x,y))
            if i==0 and not mv:
                j=abs(math.sin((t-ARR)*6.5))*34*z*(1 if t<T3 else .35); k=RH*z/460*1.05; over(img,CH,sim(222,430,k,X_,Y_-j+4*z)); continue
            ph=(s/95+i*.31) if mv else i*.3; fr_=SP[i][int(ph*12)%12]; k=RH*z/460; over(img,fr_,sim(230,421,k,X_,Y_+6*z,an*.9))
        cloud(N1,mixf(1500,base+30,r),2.3,.96,.35,1.0 if r<1 else 1.0)
        e=eo(seg(t,.0,.3))*(1-seg(t,T1+.1,T1+.4)); put(img,H1,540,330,1,e) if t>.0 else 0
        k=back(seg(t,T2,T2+.3))*1; put(img,H2,540,330,max(.01,k),1-seg(t,T3-.25,T3)) if t>T2 else 0
        if T2+.9<t<T4:
            for i,(q,(lx,ly)) in enumerate(((( ws*.545,hs*.40),(815,1010)),((PK[0]+60,PK[1]+190),(270,600)))):
                u=seg(t,T3+.25+i*.35,T3+.5+i*.35)*(1-seg(t,T3+2.0,T3+2.25))
                if u>0:
                    x,y=cv(q); cv2.line(img,(int(lx),int(ly)),(int(mixf(lx,x,u)),int(mixf(ly,y,u))),(255,255,255),5,cv2.LINE_AA); cv2.circle(img,(int(x),int(y)),11,(60,230,200),-1,cv2.LINE_AA) if u>.9 else 0; put(img,LB[i],lx,ly,back(u))
        if t>T3+2.2:
            q=1-seg(t,T4-.2,T4); u=back(seg(t,T3+2.2,T3+2.5)); put(img,C1,540,330,max(.01,u),q); u=back(seg(t,T3+2.8,T3+3.1)); put(img,C2,540,520,max(.01,u*(1+.03*math.sin(t*7))),q)
        if t>T4: put(img,E1,540,350,max(.01,back(seg(t,T4,T4+.3))))
        put(img,DS,960,60); return img
if MODE=='giant':
    V1,V2,V3='reel-camp-hot-giant-1','reel-camp-hot-giant-2','reel-camp-flextail-follow'; T1=dur(V1)+.55; T2=T1+2.6; T3=T2+dur(V2)+.35; TOT=T3+dur(V3)+.6
    import os
    g0,g1=[cv2.imread(D+(f'G{i}.png' if os.path.exists(D+f'G{i}.png') else f'g{i}.png')) for i in(0,1)]; g0,g1=[cv2.resize(g,(1512,2688),interpolation=cv2.INTER_CUBIC) for g in(g0,g1)]; lin=lambda a:(a.astype(np.float32)/255)**2.2; G0=lin(g0); G1=lin(g1); DL=np.clip(G1-G0,0,None)
    bl=cv2.resize(DL,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); bl=cv2.GaussianBlur(bl,(0,0),16)*.07+cv2.GaussianBlur(bl,(0,0),46)*.05; GLOW=cv2.resize(bl,(1512,2688)); LC=(735,1300); TX=(530,1650)
    H1a=lines([('רגע.',head(150),wh)]); H1b=lines([('',head(150),wh),('מי השאיר פה פנס?',head(100),WARM)],gap=142); H2=lines([('האמיתי',head(124),wh),('נכנס לתיק',head(130),WARM)],gap=140); H3=lines([('הכתובת להקלדה',body(56),wh),],h=180); UR=label('myripo.com/camping-store',body(58),INK,(255,200,110,255),40,18); E1=lines([('אהבתם?',head(116),wh),('תעקבו אחרינו',head(92),WARM),('לעוד תוכן מעניין',head(92),WARM)],h=460,gap=124); DS=label('הדמיה',body(44),wh,(0,0,0,150),30,14)
    r=np.random.default_rng(1); BUG=r.random((26,5))
    EV=dict(V=[(V1,.2),(V2,T2),(V3,T3)],TOT=TOT,pop=[T2+.2],tick=[T1-.02,T1+.14,T1+.30],boom=[T1+.42],whoosh=[T1+.35],mus=('chill','Am-Dm-E-Am',90),mv=.11)
    def hand(t,f): return sum(a*math.sin(t*w*2*math.pi+p+f) for a,w,p in((9,.23,0),(5,.61,1.3),(2.6,1.37,2.1),(1.1,2.9,.4)))
    def scene(t):
        q=t-T1; on=0 if q<0 else (.35 if q<.08 else 0 if q<.16 else .5 if q<.24 else 0 if q<.42 else 1-.25*math.exp(-(q-.42)*3)*abs(math.cos((q-.42)*22))); on*=1+.012*math.sin(t*9)
        rv=eio(seg(t,1.0,2.5)); z=1080/1512*(mixf(2.7,1.14,rv)+.07*seg(t,2.5,TOT)); PX,PY_=mixf(TX[0],LC[0],rv),mixf(TX[1],LC[1]-30,rv); sh=18*math.exp(-max(0,q-.42)*5)*(q>.42)
        M=sim(PX,PY_,z,550+hand(t,0)*1.3+sh*math.sin(t*60),1030+hand(t,2)*1.5+sh*math.cos(t*47),hand(t,4)*.0009)
        a=warp(G0,M)+warp(DL,M)*on*.9+warp(GLOW,M)*on*1.2; a=1-np.exp(-a*1.25)*1.0 if 0 else a/(1+a*.12)
        img=np.clip(a,0,1)**(1/2.2); img=(img+.22*on*(img*img*(3-2*img)-img))*255
        if on>.5:
            for b in BUG[:0]:
                x=LC[0]+(b[0]-.5)*560+60*math.sin(t*(1+b[2])+b[3]*6); y=LC[1]-60+(b[1]-.5)*640+50*math.sin(t*(1.4+b[3])+b[2]*6); p=M@[x,y,1]; cv2.circle(img,(int(p[0]*8),int(p[1]*8)),int((1.6+2*b[4])*8),(170,225,255),-1,cv2.LINE_AA,3)
        n=np.random.default_rng(int(t*30)).normal(0,1.5,(H//2,W//2)).astype(np.float32); img+=cv2.resize(n,(W,H))[...,None]
        put(img,H1a,540,330,1,1-seg(t,T1+1.0,T1+1.3)); put(img,H1b,540,330,1,eo(seg(t,1.7,1.95))*(1-seg(t,T1+1.0,T1+1.3)))
        if t>T2: put(img,H2,540,330,max(.01,back(seg(t,T2+1.5,T2+1.8))),1-seg(t,T3-.2,T3)); u=back(seg(t,T2+2.4,T2+2.7)); q=1-seg(t,T3-.2,T3); put(img,H3,540,1575,max(.01,u),q); put(img,UR,540,1680,max(.01,u),q)
        if t>T3: put(img,E1,540,350,max(.01,back(seg(t,T3,T3+.3))))
        put(img,DS,960,110); return img
if MODE=='loop':
    V1,V2='reel-photo-hot-loop-1','reel-photo-hot-loop-2'; TOT=10.; NW=4; WS=['desert','snow','sea','forest']; import os
    WI=[]
    for w in WS:
        a=cv2.imread(D+f'W_{w}.png'); a=cv2.imread(D+f't_{w}.png') if a is None else a; WI.append(cv2.resize(a,(2520,2520),interpolation=cv2.INTER_CUBIC).astype(np.float32))
    PY=[cv2.resize(a,(630,630),interpolation=cv2.INTER_AREA) for a in WI]; RG=R.pm(cv2.imread(D+'ring.png',-1)); GL=cv2.imread(D+'glass.png',0).astype(np.float32)/255; RC=(386+60,428+60); RI=641/2+6   # מרכז ורדיוס פנימי של הפילטר
    yy,xx=np.mgrid[0:GL.shape[0],0:GL.shape[1]].astype(np.float32); d=((xx-RC[0])*.75-(yy-RC[1])*.66)/RI; TINT=np.clip(d-.15,0,1)[...,None]*np.array([255,150,70],np.float32); TINT=np.dstack([TINT*GL[...,None],np.clip(d-.15,0,1)*GL*255])*.34
    K=6.4; C=np.array([540.,985.]); CT=np.array([540.,960.]); FX=(C-CT/K)/(1-1/K); RS=1125*1.0/RI/K   # קנה המידה של הטבעת בתוך העולם
    GLR=cv2.resize(GL,None,fx=1,fy=1)
    T_=[lines([('כמה עולמות',head(116),wh),('ספרתם?',head(130),LIME)],gap=140)]; EV=dict(V=[(V1,.25),(V2,6.2)],TOT=TOT,pop=[],tick=[],boom=[],whoosh=[2.05,4.55,7.05,9.5],mus=('pluck','F-G-Em-Am',96),mv=.13,loop=1)
    def layer(img,i,M,mask=None):
        s=M[0,0]; src=(WI if s>.3 else PY)[i%NW]; k=1 if s>.3 else 4; Q=M@sim(0,0,k,540-1260,960-1260); w=warp(src,Q,cv2.BORDER_REFLECT_101)
        if mask is None: img[:]=w
        else: img[:]=img*(1-mask)+w*mask
    def scene(t):
        u=(t/TOT*NW)%1; i=int(t/TOT*NW)%NW; img=np.zeros((H,W,3),np.float32); M=sim(FX[0],FX[1],K**u,FX[0],FX[1]); layer(img,i,M)
        # טשטוש רדיאלי עדין בזמן המעבר
        s=K**u
        if s>1.6: b=min(9,(s-1.6)*1.9); q=cv2.resize(img,(W//2,H//2),interpolation=cv2.INTER_AREA); img[:]=cv2.resize(cv2.GaussianBlur(q,(0,0),b),(W,H))
        for j in range(1,4):
            Rm=M@sim(RC[0],RC[1],RS,C[0],C[1]); m=np.clip(warp(GLR,Rm,cv2.BORDER_CONSTANT),0,1)[...,None]
            if RI*Rm[0,0]<4: break
            sh=cv2.GaussianBlur(cv2.resize(warp(GLR,Rm@sim(RC[0],RC[1],1.13,RC[0]+14,RC[1]+30),cv2.BORDER_CONSTANT),(270,480)),(0,0),max(1,3*Rm[0,0])); img*=1-.34*cv2.resize(sh,(W,H))[...,None]*(1-m)
            M=M@sim(CT[0],CT[1],1/K,C[0],C[1]); layer(img,i+j,M,m); over(img,TINT,Rm,1-eio(seg(u,.5,.97)) if j==1 else 1); over(img,RG,Rm)
        put(img,T_[0],540,330); return img
json.dump(EV,open(MODE+'_ev.json','w'))
AIL=label('קריינות: קול AI',body(28),(235,240,245),(0,0,0,110),20,8)
def frame(n):
    img=scene(n/FPS); put(img,AIL,170,1870); return np.clip(img,0,255).astype(np.uint8)
if MD=='test':
    ts=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else np.linspace(.2,EV['TOT']-.4,14); fs=[cv2.resize(frame(int(x*30)),(290,516),interpolation=cv2.INTER_AREA) for x in ts]; k=7; fs+=[np.zeros_like(fs[0])]*(-len(fs)%k); cv2.imwrite(f'sh_{MODE}.jpg',np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)]))
elif MD=='one': cv2.imwrite(f'one_{MODE}.jpg',frame(int(float(sys.argv[3])*30)))
else:
    a,b=[int(x) for x in sys.argv[3].split(':')] if len(sys.argv)>3 else (0,int(EV['TOT']*FPS)); o=sys.argv[4] if len(sys.argv)>4 else f'{MODE}_v.mp4'
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {o}',shell=True,stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
