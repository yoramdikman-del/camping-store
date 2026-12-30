import cv2,numpy as np,sys,math,subprocess,json,os
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30; MODE='tt' if 'tt' in sys.argv else 'word'
BPM=112; B=60/BPM
beats=[4,4,3,3,3,3,2,4,6,4]; T=[0]
for b in beats: T.append(T[-1]+b*B)
TOT=T[-1]; LIME=(195,235,50); INK=(14,18,20)
FD='/home/claude/camping-store/engine/brand/fonts/'
def font(s,w=900): f=ImageFont.truetype(FD+'Heebo[wght].ttf',s); f.set_variation_by_axes([w]); return f
def label(txt,size,fill,bg=None,w=900,pad=(44,20),r=34,shadow=True,ltr=False):
    f=font(size,w); d=ImageDraw.Draw(Image.new('L',(8,8))); kw=dict(direction='ltr' if ltr else 'rtl'); x0,y0,x1,y1=d.textbbox((0,0),txt,font=f,**kw); asc,desc=f.getmetrics()
    px,py=pad if bg else (30,22); w_,h_=x1-x0+2*px,(asc+desc)+2*py-int(size*.25); im=Image.new('RGBA',(w_,h_),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle((0,0,w_-1,h_-1),r,fill=bg)
    p=(px-x0,py-int(size*.16))
    if shadow and not bg:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((p[0],p[1]+4),txt,font=f,fill=(0,0,0,230),**kw); a=np.array(sh); a[...,3]=np.clip(cv2.GaussianBlur(a[...,3].astype(np.float32),(0,0),9)*1.5,0,235); im=Image.alpha_composite(Image.fromarray(a),im); d=ImageDraw.Draw(im)
    d.text(p,txt,font=f,fill=fill+(255,),**kw); a=np.array(im).astype(np.float32); a[...,:3]=a[...,2::-1]; return a
def put(img,s,cx,cy,sc=1,al=1):
    if al<=0 or sc<=0.02: return
    if abs(sc-1)>1e-3: s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    h,w=s.shape[:2]; x,y=int(round(cx-w/2)),int(round(cy-h/2)); x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    p=s[y0-y:y1-y,x0-x:x1-x]; a=p[...,3:]/255*al; img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-a)+p[...,:3]*a
seg=lambda t,a,b:min(1,max(0,(t-a)/(b-a))); eo=lambda u:1-(1-u)**3; eio=lambda u:u*u*(3-2*u); back=lambda u:1+2.7*(u-1)**3+1.7*(u-1)**2 if u>0 else 0
# --- ערכה: ניקוי הכיתוב העליון והרחבת הרקע
k=cv2.imread('kit4.png').astype(np.float32); S=4; hh,ww=k.shape[:2]
R=np.random.default_rng(1); nz=lambda h,w:(lambda q:q/q.std()*1.7)(cv2.GaussianBlur(R.normal(0,1,(h,w)).astype(np.float32),(0,0),1.6))[...,None]
def fitx(row,oks,n):   # עקומה חלקה לאורך השפה, מאזורי רקע נקיים בלבד
    x=np.arange(n)/n*2-1; return np.stack([np.polyval(np.polyfit(x[oks],row[oks,c],2),x) for c in range(3)],1).astype(np.float32)
okx=np.zeros(ww,bool)
for p,q in((8,120),(382,424),(502,572),(655,792)): okx[p*4:q*4]=1
top=fitx(k[4*186:4*194].mean(0),okx,ww)          # צבע הרקע מתחת לכיתוב
m=np.zeros((hh,ww),np.float32); m[0:4*150]=1; m[0:4*183,4*545:]=1; m=cv2.GaussianBlur(m,(0,0),14)[...,None]
k=k*(1-m)+(top[None]+nz(hh,ww))*m
PY,PX=2000,600; allx=np.ones(ww,bool); bot=fitx(k[-16:].mean(0),allx,ww)
col=np.vstack([np.repeat(top[None],PY,0),k,np.repeat(bot[None],PY,0)]); del k
j=PY+hh; w_=np.linspace(0,1,48)[:,None,None]; col[j-48:j]=col[j-48:j]*(1-w_)+bot[None]*w_
L_=cv2.GaussianBlur(col[:,4:24].mean(1,keepdims=True),(1,0),0,sigmaY=60) if 0 else cv2.blur(col[:,4:24].mean(1)[:,None],(1,161)).reshape(-1,1,3); R_=cv2.blur(col[:,-24:-4].mean(1)[:,None],(1,161)).reshape(-1,1,3)
v_=np.linspace(0,1,48)[None,:,None]; col[:,:48]=L_*(1-v_)+col[:,:48]*v_; col[:,-48:]=col[:,-48:]*(1-v_)+R_*v_
big=np.hstack([np.repeat(L_,PX,1),col,np.repeat(R_,PX,1)]); del col
big[:PY]+=nz(PY,big.shape[1]); big[PY+hh:]+=nz(PY,big.shape[1]); big[PY:PY+hh,:PX]+=nz(hh,PX); big[PY:PY+hh,-PX:]+=nz(hh,PX)
big=np.clip(big,0,255).astype(np.uint8); half=cv2.resize(big,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
th=cv2.imread('thorn4.png'); thh=cv2.resize(th,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def cam(src,s,cx,cy,w,sy=960,ox=0,oy=0,rot=0):   # מרכז (קואורדינטות מקור), רוחב נראה
    z=W/w; q=z/s; M=cv2.getRotationMatrix2D((0,0),rot,q); M[:,2]+=np.array([540,sy])-M[:,:2]@np.array([(cx+ox)*s,(cy+oy)*s]); return cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32),z
def kcam(cx,cy,w,sy): 
    src,s=(big,4) if W/w>2 else (half,2); return cam(src,s,cx,cy,w,sy,600/4,PY/4)
# פריטים: (מרכז x,y, רוחב נראה, מלבן)
IT=dict(bag=(252,322,400,(134,168,370,478)),lev=(537,314,420,(428,180,650,446)),scuf=(461,711,270,(420,668,510,768)),patch=(500,640,470,(300,474,676,768)),tool=(212,634,400,(146,516,282,768)),all=(402,470,800,None))
SEQ=['bag','lev','scuf','patch','tool','all']; 
CAP={'bag':('הכול בתיק','אחד קטן'),'lev':('מנופים','מוציאים את הצמיג'),'scuf':('משטח שיוף','משייפים סביב החור'),'patch':('דבק וטלאי','סוגרים את החור'),'tool':('ובנוסף','כלי רב-שימושי'),'all':('ערכת תיקון','של ROCKBROS')}
CP={a:(label(b[0],104,(255,255,255)),label(b[1],82 if len(b[1])>13 else 92,LIME)) for a,b in CAP.items()}
NUM={a:label(n,74,INK,LIME+(255,),pad=(34,14),r=60) for a,n in(('lev','1'),('scuf','2'),('patch','3'))}
A1=(label('קוץ אחד.',138,(255,255,255)),label('האוויר יוצא.',118,LIME)); A2=(label('רק מנפחים?',118,(255,255,255)),label('הוא ייצא שוב.',112,LIME)); FIT=label('לצמיג עם פנימית',56,(255,255,255),(0,0,0,150),w=700,pad=(36,16),r=30)
Q1=label('רוצים את הקישור?' if MODE=='word' else 'רוצים כזאת בתיק?',98,(255,255,255)); Q2=label('כתבו בתגובה' if MODE=='word' else 'הכתובת להקלדה',70,(255,255,255),w=700)
Q3=label('צבר',190,INK,LIME+(255,),pad=(90,26),r=54) if MODE=='word' else label('myripo.com/bike-store',78,INK,LIME+(255,),pad=(44,28),r=44,ltr=True); Q4=label('ונשלח לכם בהודעה פרטית',62,(255,255,255),w=700)
E1=[label('אהבתם?',140,(255,255,255)),label('תעקבו אחרינו',104,LIME),label('לעוד תוכן מעניין',98,LIME)]; PSI=label('PSI',58,(255,255,255),w=700,ltr=True)
DG={n:label(str(n),150,(255,255,255),ltr=True) for n in range(0,41)}
Yv=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; TOPD=1-.62*np.clip((.36-Yv)/.30,0,1)**.9; BOTD=1-.55*np.clip((Yv-.66)/.3,0,1)
def gauge(img,cx,cy,v,al,shake=0):   # מד לחץ, 0..1
    ov=img.copy(); cv2.ellipse(ov,(cx,cy),(212,212),0,150,390,(70,72,74),30,cv2.LINE_AA); 
    col=np.array([50,235,195])*v+np.array([60,70,240])*(1-v)
    if v>.004: cv2.ellipse(ov,(cx,cy),(212,212),0,150,150+240*v,tuple(float(c) for c in col),30,cv2.LINE_AA)
    img[:]=img*(1-al)+ov*al; put(img,DG[int(round(v*35))],cx+shake,cy-10,1,al); put(img,PSI,cx,cy+110,1,al)
def cap2(img,pair,t,a,b,y=340,gap=136):
    e=back(seg(t,a,a+.24)); o=1-seg(t,b-.1,b); put(img,pair[0],540,y,max(.03,.6+.4*e),min(1,seg(t,a,a+.1))*o); e2=eo(seg(t,a+.14,a+.4)); put(img,pair[1],540,y+gap+int(34*(1-e2)),1,e2*o)
def spot(img,it,z,cx,cy,sy,al):
    r=IT[it][3]
    if r is None or al<=0: return
    x0,y0,x1,y1=[int(v) for v in((r[0]-cx)*z+540,(r[1]-cy)*z+sy,(r[2]-cx)*z+540,(r[3]-cy)*z+sy)]; p=16; M=np.zeros((H//4,W//4),np.float32); cv2.rectangle(M,((x0-p)//4,(y0-p)//4),((x1+p)//4,(y1+p)//4),1,-1); M=cv2.resize(cv2.GaussianBlur(M,(0,0),11),(W,H))[...,None]; img*=1-al*.72*(1-M); img+=al*M*img*.16
def scene(t):
    if t<T[2]:
        u=seg(t,0,T[2]); w=620-250*eio(seg(t,0,T[1]))-60*seg(t,T[1],T[2]); punch=.04*math.exp(-((t-T[1])%99 if t>=T[1] else t)*8); zoom=eio(seg(t,T[2]-.28,T[2]))
        w=w*(1-punch)*(1-.86*zoom); cx,cy=450-10*u,590-40*u; cx=cx+(435-cx)*zoom; cy=cy+(566-cy)*zoom; j=(t<T[2]-.3 and t>=T[1])*0
        img,z=cam(th if W/w>2 else thh,4 if W/w>2 else 2,cx,cy,w,1010); img*=TOPD
        if t<T[1]: cap2(img,A1,t,.02 if t>.0 else 0,T[1]) if t>.02 else None
        else: cap2(img,A2,t,T[1],T[2]-.05)
        if t<.12: put(img,A1[0],540,350,1,1)
        # טבעת סביב הקוץ
        px,py=(437-cx)*z+540,(565-cy)*z+1010
        if .45<t<T[1]-.1:
            for d in(0,.45):
                v=((t-.45-d)%.9)/.9
                if t>.45+d: ov=img.copy(); cv2.circle(ov,(int(px),int(py)),int(60+190*eo(v)),(50,235,195),9,cv2.LINE_AA); q=(1-v)**1.4; img=img*(1-q)+ov*q
        if t<T[1]: g=1-eo(seg(t,.5,T[1]-.15))*.97; al=eo(seg(t,.25,.45))
        else: # מנפחים ושוב יורד
            q=(t-T[1])/B; g=.03+.97*(eo(min(1,q/1.3)) if q<1.5 else max(0,1-eo(seg(q,1.6,3.3)))); al=1
        gauge(img,540,1440,g,al*(1-seg(t,T[2]-.34,T[2]-.2)),int(5*math.sin(t*70)) if t>=T[1] and (t-T[1])/B<1.4 else 0)
        img*=1-.96*eio(seg(t,T[2]-.16,T[2])); return img
    if t<T[8]:
        i=next(i for i in range(6) if t<T[3+i]); it=SEQ[i]; t0=T[2+i]; t1=T[3+i]; c=IT[it]; pv=IT[SEQ[i-1]] if i else (252,322,170,None); q=eio(seg(t,t0-.0,t0+.3)); q=1-(1-seg(t,t0,t0+.34))**3
        cx,cy=[pv[n]+(c[n]-pv[n])*q for n in(0,1)]; lw=math.log(pv[2])+(math.log(c[2])-math.log(pv[2]))*q; hop=math.sin(math.pi*q)*(.16 if i else 0); w=math.exp(lw+hop)*(1-.05*eio(seg(t,t0+.3,t1))); sy=1090
        def shot(cx,cy,w): return kcam(cx,cy,w,sy)
        img,z=shot(cx,cy,w); dt=1/60
        if i and .02<q<.95:   # טשטוש תנועה
            acc=img; n=1
            for d in(-1,1):
                q2=1-(1-seg(t+d*dt,t0,t0+.34))**3; a,_=shot(*[pv[n_]+(c[n_]-pv[n_])*q2 for n_ in(0,1)],w); acc=acc+a; n+=1
            img=acc/n
        img=img*1.12; spot(img,it,z,cx,cy,sy,eo(seg(t,t0+.12,t0+.42))*(1-seg(t,t1-.05,t1)) if it not in('bag','all') else 0)
        if it=='bag': img*=1-.95*(1-eo(seg(t,t0,t0+.25)))
        img*=.55+.45*TOPD; 
        if it in NUM: cap2(img,CP[it],t,t0+.06,t1,410); put(img,NUM[it],540,272,max(.03,back(seg(t,t0+.02,t0+.25))),1-seg(t,t1-.1,t1))
        else: cap2(img,CP[it],t,t0+.06,t1 if it!='all' else T[8],350)
        if it=='all': put(img,FIT,540,1610,1,eo(seg(t,t0+.7,t0+1.0)))
        return img
    c=IT['all']; u=seg(t,T[8],TOT); w=760+60*u; img,_=kcam(c[0],c[1],w,1180); q=eo(seg(t,T[8],T[8]+.3)); bl=cv2.GaussianBlur(cv2.resize(img,(W//4,H//4)),(0,0),1+4*q); bl=cv2.resize(bl,(W,H)); img=(img*(1-q)+bl*q)*(1.1-.68*q)
    if t<T[9]:
        o=1-seg(t,T[9]-.12,T[9]); put(img,Q1,540,560,max(.03,back(seg(t,T[8]+.05,T[8]+.33))),o); put(img,Q2,540,740,1,o*eo(seg(t,T[8]+B,T[8]+B+.25)))
        a=T[8]+2*B; put(img,Q3,540,950,max(.03,back(seg(t,a,a+.3))*(1+.025*math.sin((t-a)*2*math.pi/B)*(t>a+.3))),o*(t>a))
        if MODE=='word': put(img,Q4,540,1150,1,o*eo(seg(t,a+B,a+B+.25)))
    else:
        for n,(l,y) in enumerate(zip(E1,(700,880,1010))): put(img,l,540,y,max(.03,back(seg(t,T[9]+.09*n,T[9]+.09*n+.3))),1)
    return img
fr=lambda n: np.clip(scene(n/FPS)+GR[n%7],0,255).astype(np.uint8)
GR=[cv2.resize(R.normal(0,1.8,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(7)]
if __name__=='__main__':
    print([round(x,2) for x in T])
    if 'test' in sys.argv:
        ts=[.03,.9,1.7,2.3,3.0,3.8,4.45,5.2,6.3,7.0,7.9,8.7,9.6,10.5,11.2,12.0,13.0,14.2,15.4,17.6]
        fs=[cv2.resize(fr(int(x*30)),(270,480),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite(f'sheet_{MODE}.jpg',np.vstack([np.hstack(fs[i:i+7]) if len(fs[i:i+7])==7 else np.hstack(fs[i:i+7]+[np.zeros_like(fs[0])]*(7-len(fs[i:i+7]))) for i in range(0,len(ts),7)]))
        for x in(1.0,9.6,13.6): cv2.imwrite(f'full_{x}.jpg',fr(int(x*30)))
    else:
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_{MODE}.tmp.mp4',shell=True,stdin=subprocess.PIPE)
        for n in range(int(TOT*FPS)): p.stdin.write(fr(n).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(f'v_{MODE}.tmp.mp4',f'v_{MODE}.mp4')
