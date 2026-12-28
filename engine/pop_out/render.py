import cv2,numpy as np,subprocess,sys,math
sys.path.insert(0,'/home/claude/brand/photo')
from PIL import Image,ImageDraw,ImageFilter
from kit import head,body,KIT
W,H,FPS=1080,1920,30; TOT=16.6
NIGHT=np.array(KIT['night'][::-1],np.float32); FIRE=KIT['fire']
sc=[cv2.imread(f'sc/{k:02d}.png') for k in range(25)]; empty=cv2.imread('sc/empty.png'); full=sc[24]
def pm(a): a=a.astype(np.float32); a[...,:3]*=a[...,3:]/255; return a
def load(f,s=1,sharp=0):
    a=cv2.imread(f,-1)
    if a.shape[2]==4 and s!=1: 
        p=pm(a); p=cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); p=np.clip(p,0,255)
        p[...,:3]=np.minimum(p[...,:3],p[...,3:])
        if sharp: b=cv2.GaussianBlur(p[...,:3],(0,0),2.2); p[...,:3]=np.minimum(np.clip(p[...,:3]+sharp*(p[...,:3]-b),0,255),p[...,3:])
        return p
    return pm(a)
hero=load('c/hero.png',2,.5)                 # 1060x1020
spin=[load(f'c/{i:03d}.png',2.2,.5) for i in range(1,45)]
sp=[]
for s in spin:
    ys,xs=np.where(s[...,3]>30); sp.append((xs.min()+xs.max())/2); 
def pil(img): a=np.array(img); a=a[...,[2,1,0,3]]; return pm(a)
def over(dst,src,M,op=1.0):
    h,w=src.shape[:2]; c=cv2.perspectiveTransform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),M)[0]
    x0,y0=np.floor(c.min(0)).astype(int)-1; x1,y1=np.ceil(c.max(0)).astype(int)+2
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0: return
    T=np.float64([[1,0,-x0],[0,1,-y0],[0,0,1]])@M
    s=cv2.warpPerspective(src,T,(x1-x0,y1-y0),flags=cv2.INTER_AREA if abs(M[0,0])<.5 else cv2.INTER_LINEAR)*op
    r=dst[y0:y1,x0:x1]; r*=1-s[...,3:]/255; r+=s[...,:3]
def pose(src,cx,cy,s,rot=0,yaw=0,pitch=0,ax=None):
    h,w=src.shape[:2]; ax=w/2 if ax is None else ax; f=1800.
    a,b,g=math.radians(rot),math.radians(yaw),math.radians(pitch)
    Rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
    Ry=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    Rx=np.array([[1,0,0],[0,math.cos(g),-math.sin(g)],[0,math.sin(g),math.cos(g)]])
    R=Rz@Rx@Ry; A=np.array([[s,0,-ax*s],[0,s,-h/2*s],[0,0,1.]])
    P=np.array([[f*R[0,0],f*R[0,1],0],[f*R[1,0],f*R[1,1],0],[R[2,0],R[2,1],f]])
    return np.array([[1,0,cx],[0,1,cy],[0,0,1.]])@P@A
cl=lambda x:min(1.,max(0.,x)); seg=lambda t,a,b:cl((t-a)/(b-a))
eo=lambda x:1-(1-x)**3; eio=lambda x:x*x*(3-2*x)
back=lambda x:1+2.7*(x-1)**3+1.7*(x-1)**2
mixf=lambda a,b,x:a+(b-a)*x
# ---- layers
def chip(txt,icon):
    f=body(66); im=Image.new('RGBA',(480,190),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle([30,34,450,166],66,fill=(0,0,0,150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d=ImageDraw.Draw(im); d.rounded_rectangle([26,22,454,154],66,fill=(255,255,255,255)); N=KIT['night']; d.ellipse([334,34,442,142],fill=FIRE)
    x,y=388,88
    if icon=='cam': d.rounded_rectangle([x-32,y-18,x+32,y+24],7,fill=N); d.rectangle([x-12,y-28,x+12,y-16],fill=N); d.ellipse([x-15,y-12,x+15,y+18],fill=FIRE); d.ellipse([x-8,y-5,x+8,y+11],fill=N)
    if icon=='tel': d.rounded_rectangle([x-19,y-34,x+19,y+34],8,fill=N); d.rectangle([x-13,y-24,x+13,y+18],fill=FIRE); d.ellipse([x-4,y+22,x+4,y+30],fill=FIRE)
    if icon=='pc': d.rounded_rectangle([x-30,y-26,x+30,y+14],5,fill=N); d.rectangle([x-23,y-19,x+23,y+7],fill=FIRE); d.rounded_rectangle([x-40,y+18,x+40,y+27],4,fill=N)
    d.text((184,88),txt,font=f,fill=N,anchor='mm',direction='rtl',language='he'); return pil(im)
chips=[chip('למצלמה','cam'),chip('לטלפון','tel'),chip('למחשב','pc')]
def lines(rows,w=1080,h=420,gap=128):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); sh=Image.new('RGBA',(w,h),(0,0,0,0)); d,s=ImageDraw.Draw(im),ImageDraw.Draw(sh)
    for i,(t,f,c) in enumerate(rows):
        s.text((w/2+3,90+i*gap+6),t,font=f,fill=(0,0,0,230),anchor='mm',direction='rtl',language='he')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    for i,(t,f,c) in enumerate(rows): d.text((w/2,90+i*gap),t,font=f,fill=c,anchor='mm',direction='rtl',language='he')
    return pil(im)
wh=(255,255,255)
T1=lines([('תיק צילום',head(118),wh),('קל יותר?',head(118),FIRE)])
T2=lines([('מטען אחד קטן',head(108),wh),('3 שקעים',head(96),FIRE)])
T3=lines([('אהבתם?',head(150),wh),('תעקבו אחרינו',head(100),FIRE),('לעוד תוכן מעניין',head(88),FIRE)],h=560,gap=150)
def urlbar():
    im=Image.new('RGBA',(1080,220),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([50,50,1030,190],70,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(im); d.rounded_rectangle([44,36,1036,176],70,fill=KIT['night'],outline=FIRE,width=7)
    d.text((540,105),'myripo.com/photo-store',font=head(64),fill=wh,anchor='mm'); return pil(im)
URL=urlbar()
ai=Image.new('RGBA',(300,60),(0,0,0,0)); ImageDraw.Draw(ai).text((150,30),'קריינות: קול AI',font=body(30),fill=(255,255,255,190),anchor='mm',direction='rtl',language='he'); AI=pil(ai)
yy,xx=np.mgrid[0:H:4,0:W:4].astype(np.float32)
def glow(cx,cy,r): return cv2.resize(np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r*r)),(W,H))[...,None]
bgG=glow(540,900,430); BG=NIGHT*(1-.0)+0*bgG; BG=BG+bgG*np.array([70,95,110],np.float32)
vig=np.linspace(0,1,H)[:,None,None]
heroShadow=np.zeros((400,900,4),np.float32); cv2.ellipse(heroShadow,(450,200),(330,80),0,0,360,(0,0,0,170),-1); heroShadow=cv2.GaussianBlur(heroShadow,(0,0),36)
blurp=cv2.GaussianBlur(cv2.resize(empty,(270,480)),(0,0),7); blurp=cv2.resize(blurp,(W,H)).astype(np.float32)*.33
C0=(240+318,707+306,.6)      # תנוחת המוצר בכרטיס
def ring(img,x,y,p):
    if 0<p<1:
        o=img.copy(); cv2.circle(o,(x,y),int(40+190*eo(p)),(38,186,251),int(16*(1-p))+2,cv2.LINE_AA); a=1-p; img[:]=img*(1-a)+o*a
def page(t):
    if t<.85: return sc[min(24,int(t/.85*24.99))].astype(np.float32)
    if t<1.12: return full.astype(np.float32)
    return empty.astype(np.float32)
def scene(t):
    if t>=12.62: # סיום
        img=blurp.copy(); u=t-12.62
        over(img,hero,pose(hero,540,600+14*math.sin(u*2.2),mixf(.4,.72,back(cl(u/.45))),-4+3*math.sin(u*1.5),10*math.sin(u*1.7)),cl(u/.2))
        over(img,T3,pose(T3,540,1220,mixf(.7,1,back(cl((u-.15)/.4)))),cl((u-.15)/.2)); over(img,URL,pose(URL,540,1640,.9),cl((u-.5)/.3)); return img
    k=eio(seg(t,1.12,1.75))*(1-eio(seg(t,8.55,9.3)))     # הטיית העמוד
    pg=page(t)
    if t>=9.25:  # לחצן הקנייה פועם
        b=.5-.5*math.cos((t-9.25)*2*math.pi/.9); s=1+.035*b; btn=pg[1755:1890,70:1010].copy(); r=cv2.resize(btn,None,fx=s,fy=s); y0,x0=1822-r.shape[0]//2,540-r.shape[1]//2; pg[y0:y0+r.shape[0],max(0,x0):x0+r.shape[1]]=r[:,:W]
        full_=1
    if t>=9.22: pg[479:1439,60:1020]=full[479:1439,60:1020]
    if k<.001: img=pg.copy() if t<1.12 or t>9.2 else pg.copy()
    else:
        img=BG.copy(); p=np.dstack([pg*mixf(1,.5,k),np.full((H,W),255,np.float32)])
        drift=(t-1.7)*k; over(img,p,pose(p,540,mixf(960,1270,k),mixf(1,.8,k),-3*k+1.2*k*drift*.6,8*k*math.sin(drift*.7),-52*k))
    ring(img,560,1040,seg(t,.86,1.3)); 
    if 1.12<=t<9.22:
        if t<1.62:                       # קפיצה החוצה, לכיוון הצופה
            x=seg(t,1.12,1.62); z=x*x*(3-2*x); s=mixf(C0[2],1.75,z**1.3); 
            over(img,heroShadow,pose(heroShadow,540,1340,mixf(.7,1.3,z)),.9*z)
            over(img,hero,pose(hero,mixf(C0[0],540,z),mixf(C0[1],880,z)-120*math.sin(math.pi*z),s,-16*z,24*z,-8*z))
        elif t<3.95:                     # סיבוב מסרטון הספק
            x=seg(t,1.62,3.8); i=min(43,int(eio(x)*43)); s=spin[i]; q=mixf(2.0,1.32,eo(seg(t,1.62,2.1)))+.35*eio(seg(t,3.6,3.95))
            over(img,heroShadow,pose(heroShadow,540,1500,1),.9)
            over(img,s,pose(s,540,1010+16*math.sin(t*3),q,0,0,0,ax=sp[i]))
        else:
            x=seg(t,3.95,4.35); y=eio(seg(t,8.55,9.22)); u=t-3.95
            s=mixf(mixf(1.35,.93,back(x)),C0[2],y); w=(1-y)
            over(img,heroShadow,pose(heroShadow,540,1420,1.15),.9*w)
            over(img,hero,pose(hero,mixf(540,C0[0],y),mixf(930+14*math.sin(u*2.4),C0[1],y)-150*math.sin(math.pi*y),s,w*(4*math.sin(u*1.3)),w*16*math.sin(u*1.6+.4),w*7*math.sin(u*1.1)))
    f=max(1-abs(t-1.62)/.09,1-abs(t-3.95)/.09,0); 
    if f>0: img+= (255-img)*.55*f
    if 1.85<t<3.95: a=seg(t,1.85,2.0)*(1-seg(t,3.75,3.92)); over(img,T1,pose(T1,540,390,mixf(.6,1,back(seg(t,1.85,2.2)))),a)
    if 4.1<t<8.6: a=seg(t,4.1,4.25)*(1-seg(t,8.4,8.55)); over(img,T2,pose(T2,540,370,mixf(.6,1,back(seg(t,4.1,4.45)))),a)
    for c,(t0,x,y) in zip(chips,CH):
        if t0<t<8.6: a=seg(t,t0,t0+.1)*(1-seg(t,8.4,8.55)); over(img,c,pose(c,x,y+8*math.sin((t-t0)*2.6),mixf(.3,1,back(seg(t,t0,t0+.35))),0),a)
    if t>9.3: over(img,URL,pose(URL,540,mixf(-150,400,back(seg(t,9.9,10.35))),1))
    if t>10.6 and t<12.62: ring(img,540,1822,((t-10.6)%1.0)/.7)
    return img
CH=[(5.75,800,1500),(6.65,300,1500),(7.45,540,1660)]
def frame(n):
    t=n/FPS
    if 1.12<=t<1.62 or 3.75<=t<4.1 or 8.55<=t<9.2:
        ts=[t+j/FPS/4*.7 for j in range(4)]; img=sum(scene(x) for x in ts)/4
    else: img=scene(t)
    over(img,AI,pose(AI,170,1880,1),.8 if t>1.3 and (t<8.6 or t>12.62) else 0)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='test':
        fs=[cv2.resize(frame(int(float(x)*30)),(324,576),interpolation=cv2.INTER_AREA) for x in sys.argv[2].split(',')]
        k=7; fs+= [np.zeros_like(fs[0])]*(-len(fs)%k); cv2.imwrite('sheet.jpg',np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {o}',shell=True,stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n)[...,::-1].tobytes())
        p.stdin.close(); p.wait()
