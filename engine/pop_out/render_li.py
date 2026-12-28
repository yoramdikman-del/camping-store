import sys,math,subprocess,cv2,numpy as np
MD=sys.argv[1]; ARG=sys.argv[2] if len(sys.argv)>2 else ''
sys.argv=['x','camp','none','']
src=open('render2.py').read(); src=src[:src.index("def frame(n):")]; exec(src)   # טוען פנס, גוונים ועזרי ציור
W,H=1080,1350; R.H=H; TOT=20.9; ACC=(255,176,64); INK=(16,20,34); wh=(255,255,255)
yy,xx=np.mgrid[0:H:2,0:W:2].astype(np.float32)
def glow(cx,cy,r): return cv2.resize(np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r*r)),(W,H))[...,None]
t1=prep('bk/t1.png',1.6,True,(0,0,240,120)); t5=prep('bk/t5.png',1.6); t4=prep('bk/t4.png',1.6)
hero=R.load('c/hero.png',2,.5); chair=prep('li/1005005561801852.png',1.2,False,None); chair[:, 552:]=0; chair[:150]=0
pot=prep('li/1005008142569447.png',1.0); pot[:230]=0; pot[600:,620:]=0; grill=prep('li/1005008895758153.png',1.2); grill[:240]=0
def tight(p):
    ys,xs=np.where(p[...,3]>40); return p[ys.min():ys.max()+1,xs.min():xs.max()+1]
hero,chair,pot,grill,t5=[tight(x) for x in(hero,chair,pot,grill,t5)]
def bbox_t(p,wm,hm): return min(wm/p.shape[1],hm/p.shape[0])
# ---- דף הקטלוג
CW,CH=476,372; GX=[552,52]; GY=[176,568,960]
ITEMS=[(chair,'כיסא מתקפל'),(pot,'סיר לשטח'),(off,'פנס מחנה'),(grill,'גריל קטן'),(t5,'כלי כיס לאופניים'),(hero,'מטען לדרך')]
POS=[(GX[i%2],GY[i//2]) for i in range(6)]
def catalog(hide=()):
    im=Image.new('RGB',(W,H),(232,234,238)); d=ImageDraw.Draw(im); d.rectangle([0,0,W,140],fill=(255,255,255)); d.line([0,140,W,140],fill=(205,208,214),width=3)
    d.text((W-52,56),'ציוד לטיולים ולרכיבה',font=head(58),fill=(60,66,80),anchor='rm',direction='rtl',language='he'); d.text((W-52,111),'חנות לדוגמה',font=body(32),fill=(130,136,150),anchor='rm',direction='rtl',language='he')
    for k in range(3): d.rounded_rectangle([52,50+k*20,108,58+k*20],4,fill=(120,126,140))
    for (x,y),(p,n) in zip(POS,ITEMS):
        d.rounded_rectangle([x,y,x+CW,y+CH],22,fill=(255,255,255),outline=(214,217,223),width=3); d.text((x+CW-26,y+CH-36),n,font=body(38),fill=(84,90,104),anchor='rm',direction='rtl',language='he')
        d.rounded_rectangle([x+26,y+CH-50,x+120,y+CH-24],12,fill=(222,225,231))
    a=np.array(im)[...,::-1].astype(np.float32)
    for i,((x,y),(p,n)) in enumerate(zip(POS,ITEMS)):
        if i in hide: continue
        over(a,p,pose(p,x+CW/2,y+150,bbox_t(p,330,262)))
    return a
CAT=catalog(); CATL=catalog((2,)); CATT=catalog((4,)); 
LC=(POS[2][0]+CW/2,POS[2][1]+150,bbox_t(off,330,262)); TC=(POS[4][0]+CW/2,POS[4][1]+150,bbox_t(t5,330,262))
BG=np.ones((H,W,3),np.float32)*np.array(INK[::-1],np.float32); BGT=BG+glow(540,640,420)*np.array([84,66,50],np.float32)
GA=glow(540,770,430); GB=glow(540,770,250)
def cap(rows): return lines(rows,h=300,gap=112)
A1=cap([('תמונת מוצר',head(100),wh),('רגילה',head(100),ACC)])
A2=cap([('מוצר שקופץ',head(108),wh),('לעיניים',head(112),ACC)]); A3=cap([('המוצר מראה',head(100),wh),('מה הוא יודע לעשות',head(88),ACC)])
A4=cap([('אותה תמונה',head(104),wh),('הצגה אחרת לגמרי',head(92),ACC)]); A5=lines([('אהבתם?',head(140),wh),('תעקבו אחריי',head(108),ACC),('לעוד תוכן מעניין',head(88),ACC)],h=520,gap=138)
LBL=[pill('6 מפתחות אלן',50),pill('2 מברגים',50),pill('3 ראשי בוקס',50)]; LP=[(805,1190),(260,1190),(540,470)]; PT=[(697,235),(150,225),(440,225)]
BEF,AFT=pill('התמונה',56),pill('הסרטון',56)
def tiltc(img,pg,k,t,dim=1):
    p=np.dstack([pg*dim,np.full((H,W),255,np.float32)]); d=t*k; over(img,p,pose(p,540,mixf(675,880,k),mixf(1,.86,k),-3*k+.5*k*d,8*k*math.sin(d*.6),-50*k))
def litc(base,L,ci,dk):
    amb=mixf(1,.11,dk); tn=np.array([1.35,1.05,.9],np.float32)*dk+(1-dk); return base*(amb*tn+dk*L*1.3*GA*COL[ci]/255)+dk*L*GB*COL[ci]*.42
def flick(t,t0):
    if t<t0: return 0
    return [.9,.15,.7,.1,.5,.8,1,1,1][int((t-t0)*30)] if t<t0+.3 else 1+.03*math.sin(t*9)
def lampscene(t):   # t מקומי: 0 = תחילת ההחשכה, האור נדלק ב-1.0
    dk=eio(seg(t,0,.45)); k=eio(seg(t,.12,.75)); L=flick(t,1.0); ci=1 if 2.55<=t<3.05 else 2 if 3.05<=t<3.55 else 0
    if k<.001: img=CATL.copy()
    else: img=BG.copy(); tiltc(img,CATL,k,t)
    if dk>0: img=litc(img,L,ci,dk)
    z=eio(seg(t,0,.7)); an=z*7*math.sin((t-.7)*2.3); s=mixf(LC[2],.70+.12*math.sin(min(1,seg(t,.35,1.0))*math.pi),z); cx=mixf(LC[0],540,z)-math.sin(math.radians(an))*360*z; cy=mixf(LC[1],800,z)-110*math.sin(math.pi*z)
    M=pose(on,cx,cy,s,an,z*10*math.sin(t*1.3))
    if L<.99: over(img,off,M); 
    if L>0: over(img,LMP[ci],M,min(1,L))
    return img
def scene(t):
    if t<3.2:
        img=CAT.copy() if t<1.3 else CATL.copy()
        if t>=1.3:
            q=seg(t,1.3,3.1); a=6*math.sin(t*22)*math.sin(math.pi*min(1,((t-1.3)%.95)/.55)) if (t-1.3)%.95<.55 else 0
            over(img,off,pose(off,LC[0],LC[1],LC[2]*(1+.05*q),a))
        z=1+.05*eio(seg(t,0,3.2)); M=np.float64([[z,0,(1-z)*LC[0]],[0,z,(1-z)*LC[1]]]); return img if t>3.12 else cv2.warpAffine(img,np.float64([[mixf(z,1,eio(seg(t,2.85,3.12))),0,(1-mixf(z,1,eio(seg(t,2.85,3.12))))*LC[0]],[0,mixf(z,1,eio(seg(t,2.85,3.12))),(1-mixf(z,1,eio(seg(t,2.85,3.12))))*LC[1]]]),(W,H),flags=cv2.INTER_LINEAR)
    if t<7.75: 
        img=lampscene(t-3.2); pop(img,A2,t,4.65,7.6,540,225); return img
    if t<12.85:
        k=1-eio(seg(t,7.75,8.0))*.0; img=BGT.copy(); u=t-7.75; tiltc(img,CATT,1,u,.5)
        TO=10.25
        if t<TO:
            z=eio(seg(t,7.8,8.35)); x=eo(seg(t,8.0,9.0)); over(img,shadow,pose(shadow,540,1050,1),.8*z)
            over(img,t5,pose(t5,mixf(800,540,z),mixf(1150,790,z)-140*math.sin(math.pi*z),mixf(.25,.62+.18*(1-x),z)*(1-.2*eio(seg(t,10.05,TO))),(1-x)*-200+4*math.sin(u*1.6)*x,16*math.sin(u*1.5)*x,8*math.sin(u*1.2)*x))
        else:
            v=t-TO; M=pose(t4,540,840+8*math.sin(v*2.2),mixf(.45,.80,back(cl(v/.35))),2.5*math.sin(v*1.4),7*math.sin(v*1.5)); over(img,shadow,pose(shadow,540,1050,1.1),.8); over(img,t4,M)
            for pl,(lx,ly),pt,t0 in zip(LBL,LP,PT,(10.6,10.95,11.3)):
                a=seg(t,t0,t0+.12)
                if a>0:
                    c=cv2.perspectiveTransform(np.float32([[[pt[0]*1.6,pt[1]*1.6]]]),M)[0,0]; e=eo(seg(t,t0,t0+.3)); o=img.copy(); cv2.line(o,(int(c[0]),int(c[1])),(int(mixf(c[0],lx,e)),int(mixf(c[1],ly,e))),ACC[::-1],6,cv2.LINE_AA); cv2.circle(o,(int(c[0]),int(c[1])),13,ACC[::-1],-1,cv2.LINE_AA); img[:]=img*(1-a)+o*a; over(img,pl,pose(pl,lx,ly,mixf(.4,1,back(seg(t,t0+.1,t0+.4)))),a)
        f=max(1-abs(t-7.78)/.1,1-abs(t-TO)/.08,0)
        if f>0: img+=(255-img)*.5*f
        pop(img,A3,t,8.4,12.7,540,225); return img
    if t<17.0:
        u=t-12.85; img=BGT.copy(); e=back(cl(u/.45)); pw,ph=470,560
        L=cv2.resize(lampscene(1.9+u*.45 if u<4 else 3.7)[330:1262,150:932].astype(np.float32),(pw,ph),interpolation=cv2.INTER_AREA)
        B=cv2.resize(cv2.imread('/tmp/s1.jpg')[0:590,215:710],(pw,ph),interpolation=cv2.INTER_AREA).astype(np.float32)
        for P,x0,tx in((B,mixf(1200,560,e),BEF),(L,mixf(-600,50,e),AFT)):
            x0=int(x0); h,w=P.shape[:2]; m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(26,0),(w-26,h),255,-1); cv2.rectangle(m,(0,26),(w,h-26),255,-1)
            for c in((26,26),(w-27,26),(26,h-27),(w-27,h-27)): cv2.circle(m,c,26,255,-1,cv2.LINE_AA)
            lay=np.dstack([P,np.full((h,w),255,np.float32)])*(m[...,None]/255.); over(img,lay,np.float64([[1,0,x0],[0,1,470],[0,0,1]])); over(img,tx,pose(tx,x0+w/2,1130,1),cl(u/.4))
        pop(img,A4,t,13.1,16.85,540,240); return img
    u=t-17.0; img=BGT.copy(); G=.9+.05*math.sin(t*3); img+=glow_end*COL[0]*.5*G; an=5*math.sin(u*2)
    over(img,t5,pose(t5,850,400+12*math.sin(u*2),mixf(.1,.29,back(cl((u-.1)/.4))),6*math.sin(u*1.3)),cl((u-.1)/.2)); over(img,hero,pose(hero,230,400+12*math.sin(u*2+2),mixf(.1,.32,back(cl((u-.2)/.4))),5*math.sin(u*1.5)),cl((u-.2)/.2))
    over(img,on,pose(on,540,370,mixf(.2,.46,back(cl(u/.4))),an),cl(u/.15)); over(img,A5,pose(A5,540,960,mixf(.7,1,back(cl((u-.15)/.4)))),cl((u-.15)/.2)); return img
def over_small(B,p,c,s):
    h,w=B.shape[:2]; q=np.zeros((H,W,3),np.float32); q[:h,:w]=B; over(q,p,pose(p,c[0],c[1],s)); B[:]=q[:h,:w]
glow_end=glow(540,400,240)
AI2=R.AI
def frame(n):
    t=n/FPS; fastt=3.2<=t<3.95 or 7.8<=t<8.4 or 12.85<=t<13.2
    img=sum(scene(min(t+j/FPS/4*.7,TOT)) for j in range(4))/4 if fastt else scene(t)
    if t<3.0: 
        dk=seg(t,.1,.4)*(1-seg(t,2.85,3.05)); g=np.zeros((H,W,4),np.float32); y0=0
        pop(img,TOP1,t,.1,2.85,540,1130+0)
    if t>3.4: over(img,AI2,pose(AI2,150,1322,.85),.75)
    return np.clip(img,0,255).astype(np.uint8)
def band():
    im=Image.new('RGBA',(1000,200),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([30,40,970,175],60,fill=(0,0,0,150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d=ImageDraw.Draw(im); d.rounded_rectangle([30,26,970,160],60,fill=INK)
    d.text((500,93),'חנות אינטרנטית אופיינית',font=head(62),fill=wh,anchor='mm',direction='rtl',language='he'); return pil(im)
TOP1=band()
if MD=='test':
    fs=[cv2.resize(frame(int(float(x)*30)),(324,405),interpolation=cv2.INTER_AREA) for x in ARG.split(',')]; k=7; fs+=[np.zeros_like(fs[0])]*(-len(fs)%k); cv2.imwrite('sheet_li.jpg',np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)]))
else:
    a,b=int(sys.argv[0]=='z'),0
    lo,hi=[int(x) for x in ARG.split('-')]
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p li_{lo}.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(lo,hi): p.stdin.write(frame(n)[...,::-1].tobytes())
    p.stdin.close(); p.wait()
