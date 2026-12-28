import sys,math,subprocess,cv2,numpy as np
import render as R
from render import over,pose,pil,lines,seg,eio,eo,back,mixf,cl,head,body,Image,ImageDraw,ImageFilter,glow
W,H,FPS=1080,1920,30; MODE=sys.argv[1]; CAMP=MODE=='camp'
D='cam' if CAMP else 'bk'; TOT=17.7 if CAMP else 17.6
ACC=(255,176,64) if CAMP else (200,230,60); INK=(16,20,34) if CAMP else (18,22,26); wh=(255,255,255)
BG=np.ones((H,W,3),np.float32)*np.array(INK[::-1],np.float32)
if not CAMP: BG=BG+glow(540,950,460)*np.array([48,84,74],np.float32)
sc=[cv2.imread(f'{D}/sc/{k:02d}.png') for k in range(25)]; full=sc[24]; empty=cv2.imread(f'{D}/sc/empty.png')
def prep(f,s=2,fix=False,wipe=None):
    a=cv2.imread(f,-1)
    if wipe: x0,y0,x1,y1=wipe; a[y0:y1,x0:x1,3]=0
    if fix: a[...,3]=np.clip(a[...,3].astype(np.float32)*1.9-25,0,255).astype(np.uint8)
    p=R.pm(a); p=np.clip(cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC),0,255); b=cv2.GaussianBlur(p[...,:3],(0,0),2)
    p[...,:3]=np.minimum(np.clip(p[...,:3]+.45*(p[...,:3]-b),0,255),p[...,3:]); return p
def pill(t,size=60):
    f=head(size); w=int(ImageDraw.Draw(Image.new('L',(9,9))).textlength(t,font=f,direction='rtl',language='he'))+90; im=Image.new('RGBA',(w+60,190),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle([30,44,w+30,164],60,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im)
    d.rounded_rectangle([30,30,w+30,150],60,fill=wh,outline=ACC,width=7); d.text((w/2+30,90),t,font=f,fill=INK,anchor='mm',direction='rtl',language='he'); return pil(im)
def url(t):
    im=Image.new('RGBA',(1080,220),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([50,50,1030,190],70,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(im); d.rounded_rectangle([44,36,1036,176],70,fill=INK,outline=ACC,width=7); s=66
    while d.textlength(t,font=head(s))>880: s-=2
    d.text((540,105),t,font=head(s),fill=wh,anchor='mm'); return pil(im)
URL=url('myripo.com/camping-store' if CAMP else 'myripo.com/bike-store')
T3=lines([('אהבתם?',head(150),wh),('תעקבו אחרינו',head(100),ACC),('לעוד תוכן מעניין',head(88),ACC)],h=560,gap=150)
if CAMP: T1=lines([('ערב בחוץ',head(122),wh),('באור חם ונעים',head(104),ACC)]); T2=lines([('פנס מחנה אחד',head(108),wh),('3 גווני אור',head(100),ACC)])
else: T1=lines([('16 ב-1',head(130),wh),('בכיס אחד',head(122),ACC)]); T2=lines([('כלי קטן אחד',head(112),wh)],h=200)
def ring(img,x,y,p):
    if 0<p<1:
        o=img.copy(); cv2.circle(o,(x,y),int(40+190*eo(p)),tuple(ACC[::-1]) if CAMP else (20,90,232),int(16*(1-p))+3,cv2.LINE_AA); a=1-p; img[:]=img*(1-a)+o*a
shadow=np.zeros((400,900,4),np.float32); cv2.ellipse(shadow,(450,200),(330,70),0,0,360,(0,0,0,190),-1); shadow=cv2.GaussianBlur(shadow,(0,0),36)
def page(t,TR):
    if t<.85: return sc[min(24,int(t/.85*24.99))].astype(np.float32)
    p=(full if (t<TP or t>=TR) else empty).astype(np.float32)
    if t>TR+.05:
        b=.5-.5*math.cos((t-TR)*2*math.pi/.9); s=1+.03*b; y0,y1,x0,x1=1646,1782,68,984; r=cv2.resize(p[y0:y1,x0:x1].copy(),None,fx=s,fy=s); cy,cx=(y0+y1)//2,(x0+x1)//2
        a=max(0,cx-r.shape[1]//2); p[cy-r.shape[0]//2:cy-r.shape[0]//2+r.shape[0],a:a+r.shape[1]]=r[:,:W-a]
    return p
def tilt(img,pg,k,t,dim):
    p=np.dstack([pg*dim,np.full((H,W),255,np.float32)]); d=(t-1.7)*k
    over(img,p,pose(p,540,mixf(960,1270,k),mixf(1,.8,k),-3*k+.6*k*d,8*k*math.sin(d*.6),-52*k))
def pop(img,l,t,a,b,x,y,s=1):
    if a<t<b+.15: over(img,l,pose(l,x,y,s*mixf(.5,1,back(seg(t,a,a+.35)))),seg(t,a,a+.12)*(1-seg(t,b,b+.15)))
# ================= קמפינג
if CAMP:
    TP,TB,TR,TE=1.0,9.1,9.8,13.72
    on=prep('cam/lamp.png'); lum=on[...,:3].max(2,keepdims=True); sat=np.clip((lum-70)/90,0,1)
    a=np.zeros_like(sat); a[500:970]=1; bodym=cv2.GaussianBlur((sat*a)[...,0],(0,0),3)[...,None]
    g=on[...,:3].mean(2,keepdims=True)
    def tint(c): o=on.copy(); o[...,:3]=on[...,:3]*(1-bodym)+np.clip(g*np.array(c,np.float32),0,on[...,3:])*bodym; return o
    lampW=tint((1.18,1.1,1.05)); lampR=tint((.22,.2,1.25)); off=on.copy(); off[...,:3]=np.clip(g*np.array([.52,.45,.42],np.float32),0,255)*(1-bodym)+bodym*np.array([84,76,72],np.float32)*(on[...,3:]/255)*(.75+.25*g/255)
    COL=[np.array([60,165,255],np.float32),np.array([255,240,225],np.float32),np.array([40,30,255],np.float32)]; LMP=[on,lampW,lampR]
    G1=[glow(540,y,470) for y in(1000,)][0]; G2=glow(540,1000,270); C0=(47.5+465*.985,479+296*.985,.985/2)
    RNG=np.random.default_rng(5); drops=RNG.random((170,3))
    blurp=cv2.resize(cv2.GaussianBlur(cv2.resize(empty,(270,480)),(0,0),7),(W,H)).astype(np.float32)
    def light(t):
        if t<1.9: return 0
        if t<2.2: return [0.9,.15,.7,.1,.5,.8,1,1,1][int((t-1.9)*30)%9]
        return 1+.03*math.sin(t*9)
    def cidx(t): return 1 if 5.35<=t<5.95 else 2 if 5.95<=t<6.55 else 0
    def lit(base,L,ci,dk):
        amb=mixf(1,.11,dk); tn=np.array([1.35,1.05,.9],np.float32)*dk+(1-dk); c=COL[ci]/255
        return base*(amb*tn+dk*L*1.25*G1*c)+dk*L*G2*COL[ci]*.42
    def scene(t):
        if t>=TE:
            u=t-TE; an=6*math.sin(u*2); img=lit(blurp*.55,1,0,1)
            o=pose(on,540+math.sin(math.radians(-an))*300,590,mixf(.45,.64,back(cl(u/.45))),an); over(img,on,o); img+=G2*0
            over(img,T3,pose(T3,540,1290,mixf(.7,1,back(cl((u-.15)/.4)))),cl((u-.15)/.2)); over(img,URL,pose(URL,540,1660,.9),cl((u-.5)/.3)); return img
        dk=eio(seg(t,.95,1.4))*(1-eio(seg(t,TB,TR))); k=eio(seg(t,1.1,1.75))*(1-eio(seg(t,TB,TR))); L=light(t); ci=cidx(t); pg=page(t,TR)
        if k<.001: img=pg.copy()
        else: img=BG.copy(); tilt(img,pg,k,t,1)
        if dk>0: img=lit(img,L,ci,dk)
        ring(img,520,770,seg(t,.86,1.3))
        if TP<=t<TR:
            z=eio(seg(t,TP,1.6)); y=eio(seg(t,TB,TR)); w=z*(1-y); an=w*(7*math.sin((t-1.6)*2.3)*math.exp(-(max(0,t-1.6))*.12)); s=mixf(C0[2],.80+.10*math.sin(min(1,seg(t,1.3,1.9))*math.pi),w)
            cx=mixf(C0[0],540,w)-math.sin(math.radians(an))*420*w; cy=mixf(C0[1],1010,w)-90*math.sin(math.pi*z)*(z<1)
            M=pose(on,cx,cy,s,an,w*10*math.sin(t*1.3)); q=max(L,1-z) if t<1.6 else L
            if q<.99: over(img,off,M); over(img,LMP[ci],M,min(1,q)) if q>0 else None
            else: over(img,LMP[ci],M)
        if 6.6<t<8.0 : # גשם
            a=seg(t,6.6,6.8)*(1-seg(t,7.75,8.0)); o=np.zeros((H,W,3),np.uint8)
            for x,y,v in drops:
                yy=int(((y+t*(1.5+v))%1.15)*H)-150; xx=int(x*W*1.1-yy*.05); cv2.line(o,(xx,yy),(xx-5,yy+int(50+60*v)),(255,235,215),2 if v<.7 else 3,cv2.LINE_AA)
            img+=o.astype(np.float32)*.42*a
        pop(img,T1,t,2.25,4.45,540,370); pop(img,T2,t,4.65,9.0,540,340)
        pop(img,P[0],t,5.3,6.6,540,1690); pop(img,P[1],t,6.7,7.65,540,1690); pop(img,P[2],t,7.75,9.0,540,1690)
        if t>TR: over(img,URL,pose(URL,540,mixf(-150,410,back(seg(t,10.6,11.05))),1))
        if t>11.4: ring(img,540,1714,((t-11.4)%1.0)/.7)
        return img
    P=[pill('אור חם, לבן ואדום'),pill('עמיד במים IPX8'),pill('מטעין גם את הטלפון')]
    fast=lambda t: 1.0<=t<1.65 or TB<=t<TR
else:
    TP,TB,TR,TE=1.12,9.1,9.75,13.68; TO=4.72
    t1=prep('bk/t1.png',1.6,True,(0,0,240,120)); t5=prep('bk/t5.png',1.6); t4=prep('bk/t4.png',1.6)
    q=.985/.8; C0=(47.5+400*q,479+(60+370)*q,q/1.6)
    blurp=cv2.resize(cv2.GaussianBlur(cv2.resize(empty,(270,480)),(0,0),7),(W,H)).astype(np.float32)*.30
    PT=[(697,235),(150,225),(440,225)]; LB=[('6 מפתחות אלן',800,1420,5.0),('2 מברגים',250,1420,6.55),('3 ראשי בוקס',540,640,7.35)]; PL=[pill(x[0],56) for x in LB]
    def scene(t):
        if t>=TE:
            u=t-TE; img=blurp.copy(); over(img,t5,pose(t5,540,600+14*math.sin(u*2.2),mixf(.4,.78,back(cl(u/.45))),-3+3*math.sin(u*1.5),12*math.sin(u*1.7)),cl(u/.2))
            over(img,T3,pose(T3,540,1220,mixf(.7,1,back(cl((u-.15)/.4)))),cl((u-.15)/.2)); over(img,URL,pose(URL,540,1640,.9),cl((u-.5)/.3)); return img
        k=eio(seg(t,1.12,1.75))*(1-eio(seg(t,TB,TR))); pg=page(t,TR)
        if k<.001: img=pg.copy()
        else: img=BG.copy(); tilt(img,pg,k,t,mixf(1,.42,k))
        ring(img,600,1050,seg(t,.86,1.3))
        if TP<=t<1.62:
            x=seg(t,1.12,1.62); z=x*x*(3-2*x); over(img,shadow,pose(shadow,540,1400,1),.8*z); over(img,t1,pose(t1,mixf(C0[0],560,z),mixf(C0[1],900,z)-110*math.sin(math.pi*z),mixf(C0[2],1.55,z**1.3),-14*z,20*z,0))
        elif 1.62<=t<TO:
            x=eo(seg(t,1.62,2.5)); u=t-1.62; sq=1-.22*eio(seg(t,4.5,4.7)); over(img,shadow,pose(shadow,540,1330,1.1),.85)
            over(img,t5,pose(t5,540,1000+14*math.sin(u*2.4),mixf(1.35,.84,x)*sq,(1-x)*-200+4*math.sin(u*1.6)*x,16*math.sin(u*1.5)*x,8*math.sin(u*1.2)*x))
        elif TO<=t<TB+.12:
            u=t-TO; x=back(cl(u/.35)); M=pose(t4,540,1030+10*math.sin(u*2.2),mixf(.45,.83,x),2.5*math.sin(u*1.4),7*math.sin(u*1.5)); over(img,shadow,pose(shadow,540,1250,1.2),.85); over(img,t4,M)
            for (tx,lx,ly,t0),pl,pt in zip(LB,PL,PT):
                a=seg(t,t0,t0+.15)*(1-seg(t,8.9,9.05))
                if a>0:
                    c=cv2.perspectiveTransform(np.float32([[[pt[0]*1.6,pt[1]*1.6]]]),M)[0,0]; e=eo(seg(t,t0,t0+.3)); o=img.copy(); p2=(int(mixf(c[0],lx,e)),int(mixf(c[1],ly,e))); cv2.line(o,(int(c[0]),int(c[1])),p2,ACC[::-1],7,cv2.LINE_AA); cv2.circle(o,(int(c[0]),int(c[1])),15,ACC[::-1],-1,cv2.LINE_AA); img[:]=img*(1-a)+o*a
                    over(img,pl,pose(pl,lx,ly,mixf(.4,1,back(seg(t,t0+.1,t0+.42)))),a)
        elif TB<=t<TR:
            y=eio(seg(t,TB+.12,TR)); over(img,t1,pose(t1,mixf(560,C0[0],y),mixf(980,C0[1],y)-120*math.sin(math.pi*y),mixf(.95,C0[2],y),-10*(1-y),14*(1-y)))
        f=max(1-abs(t-1.62)/.09,1-abs(t-TO)/.08,.6*(1-abs(t-TB-.12)/.07),0)
        if f>0: img+=(255-img)*.5*f
        pop(img,T1,t,1.95,4.5,540,390); pop(img,T2,t,4.8,8.95,540,400)
        if t>TR: over(img,URL,pose(URL,540,mixf(-150,410,back(seg(t,10.6,11.05))),1))
        if t>11.4: ring(img,540,1714,((t-11.4)%1.0)/.7)
        return img
    fast=lambda t: 1.12<=t<1.62 or TB<=t<TR
def frame(n):
    t=n/FPS
    img=sum(scene(t+j/FPS/4*.7) for j in range(4))/4 if fast(t) else scene(t)
    if 1.6<t<9 or t>TE: over(img,R.AI,pose(R.AI,170,1880,1),.8)
    return np.clip(img,0,255).astype(np.uint8)
if sys.argv[2]=='test':
    fs=[cv2.resize(frame(int(float(x)*30)),(324,576),interpolation=cv2.INTER_AREA) for x in sys.argv[3].split(',')]; k=7; fs+=[np.zeros_like(fs[0])]*(-len(fs)%k); cv2.imwrite(f'sheet_{MODE}.jpg',np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {MODE}_v.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(TOT*FPS)): p.stdin.write(frame(n)[...,::-1].tobytes())
    p.stdin.close(); p.wait()
