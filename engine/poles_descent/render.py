import sys; sys.path.insert(0,'/home/claude/brand/camping')
import numpy as np,cv2,subprocess
from PIL import Image,ImageFilter
from kit import head,body,KIT
from PIL import ImageDraw
W,H=1080,1920; TT='tt' in sys.argv; prev=[float(a) for a in sys.argv[1:] if a[0].isdigit()]
z=np.load('strip.npz'); st=z['strip'].astype(np.float32); bg=z['bg'].astype(np.float32); yA,endA,lockY,endB,tipY=z['meta']
cl=lambda x,a=0,b=1:min(b,max(a,x)); E=lambda x:(lambda k:k*k*(3-2*k))(cl(x)); O=lambda x:1-(1-cl(x))**3; L=lambda a,b,k:a+(b-a)*k
B=.75; END=16.5 if TT else 18.0
def rd(f): return np.array(Image.open(f).convert('RGB'))
# --- מסכים קבועים
def full(img,x0,x1,top):   # צילום ברוחב מלא, עם המשך עלווה מטושטש למעלה
    a=img[:,x0:x1]; s=W*1.12/a.shape[1]; a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4); bl=cv2.GaussianBlur(a,(0,0),3); a=np.clip(a*1.45-bl*.45,0,255).astype(np.float32)
    HH,WW=int(H*1.12),a.shape[1]; o=np.zeros((HH,WW,3),np.float32); y=HH-a.shape[0]; src=a[:110][::-1]; up=cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(src,(0,0),30),(WW,y+160)),(0,0),30); g_=cv2.GaussianBlur(cv2.resize(bg[200:1700].clip(0,255),(WW,y+160)),(0,0),9); k_=(np.linspace(0,1,y+160)**1.6)[:,None,None]; up=g_*.85*(1-k_)+up*k_; o[:y+160]=up; m=np.clip(np.arange(a.shape[0])/160,0,1)[:,None,None]; m=m*m*(3-2*m); o[y:]=o[y:]*(1-m)+a*m; return o
palm=rd('light.jpg')[253:930,434:969]; fa=np.array(Image.open('fold.png')); m=cv2.dilate((fa[...,3]>40).astype(np.uint8),np.ones((17,17)))
pm=np.zeros(palm.shape[:2],np.uint8); pm[:m.shape[0]]=m; small=cv2.resize(palm,None,fx=.5,fy=.5); inp=cv2.inpaint(small,cv2.resize(pm,small.shape[1::-1],interpolation=0),9,cv2.INPAINT_TELEA); inp=cv2.GaussianBlur(cv2.resize(inp,palm.shape[1::-1]),(0,0),7); f=cv2.GaussianBlur(pm.astype(np.float32),(0,0),5)[...,None]; palm=(palm*(1-f)+inp*f).astype(np.uint8)
P=full(palm,0,535,0); sP=W*1.12/535; yP=P.shape[0]-palm.shape[0]*sP
hk=full(rd('hike.png'),150,672,0)
fold=cv2.resize(fa.astype(np.float32),None,fx=sP,fy=sP,interpolation=cv2.INTER_CUBIC).clip(0,255)
pole=np.array(Image.open('pole.png')).astype(np.float32); pole=cv2.rotate(pole,cv2.ROTATE_90_CLOCKWISE); pole=cv2.resize(pole,None,fx=2.0,fy=2.0,interpolation=cv2.INTER_CUBIC).clip(0,255)
def comp(fr,l,M,blur=0):
    p=l.copy(); p[...,:3]*=p[...,3:]/255; w=cv2.warpAffine(p,np.float32(M),(W,H),flags=cv2.INTER_LINEAR)
    if blur>1: w=cv2.blur(w,(1,int(blur)|1))
    return fr*(1-w[...,3:]/255)+w[...,:3]
def view(o,zz,dx=0,dy=0): s=zz/1.12; hh,ww=o.shape[:2]; return cv2.warpAffine(o,np.float32([[s,0,W/2-ww/2*s+dx],[0,s,H-hh*s+dy+(zz-1)*H*.5]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# --- מצלמה לאורך המקל: (זמן, y במרכז, זום)
K=[(1.5,-900,1.0),(2.05,560,1.03),(3.9,760,1.10),(4.55,lockY-330,1.10),(6.6,lockY-170,1.24),(7.0,lockY+500,1.0),(8.15,tipY-120,1.05),(8.75,tipY+190,1.5),(10.35,tipY+250,1.62),(10.52,tipY+620,1.7)]
def camy(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            k=(t-a[0])/(b[0]-a[0]); slow=abs(b[1]-a[1])<400; k=k if slow else E(k); return L(a[1],b[1],k),L(a[2],b[2],E((t-a[0])/(b[0]-a[0])))
    return K[-1][1:]
def descent(t):
    y,zz=camy(t); v=abs(camy(t+1/60)[0]-camy(t-1/60)[0])*zz; cx=900+18*np.sin(t*1.1); a=.9*np.sin(t*.9)*np.pi/180
    s=zz*.82; b=cv2.warpAffine(bg,np.float32([[s,0,W/2-750*s],[0,s,H/2-(1500+y*.62)*s]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    c,sn=np.cos(a)*zz,np.sin(a)*zz; M=np.float32([[c,-sn,W/2-(c*cx-sn*y)],[sn,c,H/2-(sn*cx+c*y)+60]])
    p=st; w=cv2.warpAffine(PR,M,(W,H),flags=cv2.INTER_LINEAR)
    k=int(v*.55)
    if k>2: w=cv2.blur(w,(1,k|1)); b=cv2.blur(b,(1,max(1,int(k*.5))|1))
    return b*(1-w[...,3:]/255)+w[...,:3]
PR=st.copy(); PR[...,:3]*=PR[...,3:]/255
# --- טקסט
def tx(items):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    for (t,y,f,fill) in items:
        sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((W/2,y+5),t,font=f,fill=235,anchor='ma',direction='rtl',language='he'); sh=sh.filter(ImageFilter.GaussianBlur(11)); im.paste((8,16,12,255),(0,0),Image.fromarray((np.array(sh)*.95).astype(np.uint8))) if 0 else im.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),c) for c in(8,16,12)]+[sh]))
        ImageDraw.Draw(im).text((W/2,y),t,font=f,fill=fill,anchor='ma',direction='rtl',language='he')
    return np.array(im).astype(np.float32)
wh=(255,255,255); fi=KIT['fire']; Y=285
T=[(0.0,1.42,tx([('זה כל המקל',Y,head(118),wh),('35 ס״מ, 189 גרם',Y+150,head(76),fi),('במידה הקטנה',Y+248,body(46),wh)])),
(2.1,3.95,tx([('ידית ארוכה',Y,head(108),wh),('תופסים גבוה בירידה, נמוך בעלייה',Y+138,body(56),wh)])),
(4.65,6.65,tx([('פותחים, מכוונים, נועלים',Y,head(82),wh),('103 עד 120 ס״מ, או 115 עד 135',Y+116,body(56),wh)])),
(8.7,10.3,tx([('גומי לאבן, צלחת לבוץ',Y,head(88),wh)])),
(10.75,12.6,tx([('ויוצאים לדרך',Y,head(118),wh)]))]
def cta():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); he=dict(direction='rtl',language='he')
    if TT:
        base=tx([('מחכים לכם בחנות',Y-10,head(88),wh),('עם מדריך: איזה אורך מתאים לכם',Y+268,body(56),wh),('אהבתם? תעקבו אחרינו לעוד תוכן מעניין',Y+352,body(48),wh)]); d.rounded_rectangle([50,Y+125,W-50,Y+245],34,fill=fi); d.text((W/2,Y+184),'myripo.com/camping-store',font=head(66),fill=KIT['night'],anchor='mm')
    else:
        base=tx([('כתבו בתגובה',Y-20,body(62),wh),('אהבתם? תעקבו אחרינו לעוד תוכן מעניין',Y+352,body(48),wh)])
        for k,(w_,l_,f_) in enumerate((('שביל','לקישור למקלות',fi),('מדריך','לאורך שמתאים לכם',(255,255,255)))):
            y=Y+72+k*136; d.rounded_rectangle([W-400,y,W-70,y+116],32,fill=f_); d.text((W-235,y+55),w_,font=head(84),fill=KIT['night'],anchor='mm',**he)
            for o,c in ((4,(8,16,12)),(0,wh)): d.text((W-430,y+56+o),l_,font=body(60),fill=c,anchor='rm',**he)
    a=Image.fromarray(base.astype(np.uint8)); a.alpha_composite(im); return np.array(a).astype(np.float32)
C=cta(); num={}
def put(fr,l,k,s=1.):
    if k<=0: return fr
    if abs(s-1)>.002: l=cv2.warpAffine(l,np.float32([[s,0,W/2*(1-s)],[0,s,430*(1-s)]]),(W,H))
    a=l[...,3:]/255*k; return fr*(1-a)+l[...,:3]*a
vg=1-.42*np.clip((np.hypot((np.mgrid[:H,:W][1]-W/2)/W*1.05,(np.mgrid[:H,:W][0]-H/2)/H)-.32)/.5,0,1)[...,None]; top=(1-.42*np.clip(1-np.arange(H)/760,0,1))[:,None,None]
rng=np.random.default_rng(3); dust=[(rng.uniform(-1,1),rng.uniform(.3,1),rng.uniform(8,30),rng.random()) for _ in range(70)]
def frame(t):
    if t<1.5 or t<1.62 and 0:
        q=E(t/1.5); up=max(0,t-1.28)/.22; fr=view(P,1+.05*q,0,0)
        y=-900*(1-O(t/.22))+22*np.sin(t*4.2)*np.exp(-t*.4)+(-14 if t>.22 else 0)*np.sin((t-.22)*13)*np.exp(-(t-.22)*6)-up**2*2300; r=(1.6*np.sin(t*3)-up*14)*np.pi/180
        s=(1+.05*q)/1.12; c,sn=np.cos(r)*s,np.sin(r)*s; fw,fh=fold.shape[1],fold.shape[0]; X=W/2-P.shape[1]/2*s+fw/2*s; Yy=H-P.shape[0]*s+(yP+fh*.45)*s+.05*q*H*.5+y
        fr=comp(fr,fold,[[c,-sn,X-(c*fw/2-sn*fh*.45)],[sn,c,Yy-(sn*fw/2+c*fh*.45)]],up*130+(max(0,.2-t)*500))
    elif t<10.5:
        fr=descent(t)
        g=np.exp(-((t-5.25)/.09)**2)
        if g>.02: yy,xx=np.mgrid[:H,:W]; d=np.hypot(xx-590,yy-930); fr=fr+(np.exp(-(d/170)**2)*150*g+np.exp(-((d-330*(1+(t-5.25)*4))/16)**2)*90*g)[...,None]*np.array([1,.85,.6])
    elif t<12.75:
        q=t-10.5; sk=18*np.exp(-q*7); fr=view(hk,1.10-.08*O(q/2.2),sk*np.sin(q*70),sk*np.cos(q*61))
        if q<.9:
            lay=np.zeros((H,W,1),np.float32)
            for x,vv,r,h in dust: cv2.circle(lay,(int(W/2+x*900*O(q/.9)),int(H-60-vv*620*O(q/.8)+500*q*q)),int(r*(1+q)),float(.55*(1-q/.9)*h),-1)
            lay=cv2.GaussianBlur(lay,(0,0),7)[...,None]; fr=fr*(1-lay)+lay*np.array([214,196,160])
        fr=fr+255*np.exp(-q*16)
    else:
        q=t-12.75; s=1.0; b=cv2.warpAffine(bg,np.float32([[.9,0,W/2-675],[0,.9,-900-30*q]]),(W,H)); fr=b
        for i,(sx,a1) in enumerate(((1,-15),(-1,15))):
            e=O((q-i*.09)/.45); a=(a1+.7*np.sin(t*1.3+i))*np.pi/180; h,w=pole.shape[:2]; c,sn=np.cos(a),np.sin(a); px,py=w*.62,h*.19; cx,cy=W/2+(20*sx),1180-(1-e)*1500
            fr=comp(fr,pole if sx>0 else pole[:,::-1],[[c,-sn,cx-(c*(px if sx>0 else w-px)-sn*py)],[sn,c,cy-(sn*(px if sx>0 else w-px)+c*py)]],(1-e)*260)
        fr=fr+255*np.exp(-q*18)
    fr=(fr-128)*1.05+130; fr=np.clip(fr,0,255)*vg*top
    if 6.85<t<8.5:
        n=int(round(L(35,120,E((t-6.95)/1.15)))); 
        if n not in num: num[n]=tx([(f'{n} ס״מ',Y-10,head(170),fi if n==120 else wh)])
        fr=put(fr,num[n],E((t-6.85)/.12)*(1-E((t-8.35)/.15)),1+.08*np.exp(-max(0,t-8.1)*9)*(t>8.1))
    for a,b,l in T:
        if a<=t<b or (a==0 and t<b): fr=put(fr,l,(1 if a==0 else E((t-a)/.14))*(1-E((t-b+.12)/.12)),1+.10*(1-O((t-a)/.24)))
    if t>=12.95: fr=put(fr,C,E((t-12.95)/.15),1+.1*(1-O((t-12.95)/.26)))
    return np.clip(fr,0,255).astype(np.uint8)
if prev:
    I=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in prev]; I+=[I[0]*0]*(-len(I)%7); Image.fromarray(np.vstack([np.hstack(I[i:i+7]) for i in range(0,len(I),7)])).save('q.jpg',quality=90)
else:
    out='poles-'+('tt' if TT else 'word')+'.mp4'
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i {'a2' if TT else 'a1'}.wav -c:v libx264 -preset slow -b:v 7M -maxrate 9M -bufsize 14M -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart {out}",shell=True,stdin=-1)
    for i in range(int(END*30)): p.stdin.write(frame(i/30).tobytes())
    p.stdin.close(); p.wait()
