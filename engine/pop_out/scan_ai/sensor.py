import sys,math,subprocess,cv2,numpy as np,wave
from PIL import Image,ImageDraw,ImageFont,features
assert features.check('raqm')
W,H,FPS,TOT=1080,1920,30,26.6
B='/home/claude/src/'
RT=dict(direction='rtl',language='he')
def F(s,w=800,n='Rubik'):
    f=ImageFont.truetype(f'{B}reels/engine/brand/fonts/{n}[wght].ttf',s); f.set_variation_by_axes([w]); return f
def eo(u): u=min(max(u,0),1); return 1-(1-u)**3
def sg(t,a,b): return min(max((t-a)/(b-a),0),1)
def sm(u): return u*u*(3-2*u)
def back(u): return 1+2.2*(u-1)**3+1.2*(u-1)**2
# phone, plain, no app buttons
PW,PH,SC=640,1290,2
def phone(br=True):
    p=Image.new('RGBA',(PW*SC,PH*SC)); d=ImageDraw.Draw(p); r=lambda a,rad,c:d.rounded_rectangle([v*SC for v in a],rad*SC,fill=c)
    r((6,0,634,1290),92,(205,210,220,255)); r((12,6,628,1284),86,(14,15,18,255)); 
    r((26,20,614,1270),74,(0,0,0,0)); r((250,42,390,74),16,(8,8,10,255))
    k=Image.new('L',p.size); ImageDraw.Draw(k).rounded_rectangle([v*SC for v in (26,20,614,1270)],74*SC,fill=255)
    f=ImageDraw.Draw(p)
    x0,y0,x1,y1,l=100,330,540,790,90
    for cx,cy,sx,sy in () if not br else ((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):
        f.line([((cx)*SC,(cy+sy*l)*SC),(cx*SC,cy*SC),((cx+sx*l)*SC,cy*SC)],fill=(255,255,255,235),width=9*SC,joint='curve')
    return np.array(p),np.array(k)
P,K=phone(); PF=P[...,[2,1,0]].astype(np.float32); PA=P[...,3].astype(np.float32)/255; P0,_=phone(False); PF0=P0[...,[2,1,0]].astype(np.float32); PA0=P0[...,3].astype(np.float32)/255
def over(img,rgba,cx,cy,k=1.,op=1.):
    if op<=0 or k<.02: return
    a=rgba if abs(k-1)<.004 else cv2.resize(rgba,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x,y=int(cx-w/2),int(cy-h/2); X0,Y0,X1,Y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if X1<=X0 or Y1<=Y0: return
    a=a[Y0-y:Y1-y,X0-x:X1-x].astype(np.float32); al=a[...,3:]/255*op; img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-al)+a[...,:3]*al
def arr(p): a=np.array(p); return a[...,[2,1,0,3]]
def txt(ls,gap=1.12):
    im=Image.new('RGBA',(1000,int(sum(f.size*gap for _,f,_ in ls))+60)); y=30
    sh=Image.new('RGBA',im.size); d=ImageDraw.Draw(im); s=ImageDraw.Draw(sh)
    from PIL import ImageFilter
    for t,f,c in ls:
        yy=y+f.size*gap/2; kw={} if t.isascii() else RT
        s.text((500,yy+4),t,font=f,fill=(0,0,0,230),anchor='mm',**kw); d.text((500,yy),t,font=f,fill=c,anchor='mm',**kw); y+=f.size*gap
    return arr(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)),im))
WH=(255,255,255);RED=(226,38,46);AM=(255,205,60);INK=(20,22,28)
def tag(t):
    f=F(58,800); w=int(f.getlength(t,**RT))+90; p=Image.new('RGBA',(w,160)); d=ImageDraw.Draw(p)
    d.rounded_rectangle([0,0,w-1,116],34,fill=WH+(255,)); d.polygon([(w/2-26,114),(w/2+26,114),(w/2,156)],fill=WH+(255,)); d.text((w/2,58),t,font=f,fill=INK,anchor='mm',**RT); return arr(p)
def card(a,b):
    p=Image.new('RGBA',(840,230)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,839,229],44,fill=(16,18,24,240),outline=(255,255,255,235),width=4)
    d.rounded_rectangle([808,44,820,186],6,fill=RED+(255,)); d.text((780,70),a,font=F(44,600),fill=(215,219,226),anchor='rm',**RT); d.text((780,150),b,font=F(70,800),fill=WH,anchor='rm',**RT); return arr(p)
def pill(t):
    f=F(64,800); w=int(f.getlength(t))+100; p=Image.new('RGBA',(w,130)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,w-1,129],40,fill=AM+(255,)); d.text((w/2,65),t,font=f,fill=INK,anchor='mm'); return arr(p)

U='/mnt/user-data/uploads/'
def photo(p,x0,z=1.25):
    im=cv2.imread(U+p); im=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)[:,x0:x0+1080].astype(np.float32); return im[:1920]
SX,SY=560,470      # dust sits at the same place in every photo
A=photo('5d85bbd1-image.jpg',620); B2=photo('29f673c0-image.jpg',1560,1.85)
yg,xg=np.mgrid[0:H,0:W].astype(np.float32); rr=np.sqrt(((xg-SX)/1.08)**2+(yg-SY)**2)
DUST=(.46/(1+np.exp((np.minimum(rr,200)-21)/4.5)))[...,None]
Ad,Bd=A*(1-DUST),B2*(1-DUST)
def zoom(im,z,cx,cy,tx,ty): return cv2.warpAffine(im,np.float32([[z,0,tx-z*cx],[0,z,ty-z*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def wrap(ls,f,fill,bg,w,al='r'):
    h=len(ls)*int(f.size*1.3)+50; p=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,w-1,h-1],38,fill=bg)
    for i,(t,b) in enumerate(ls): d.text((w-34,25+f.size*1.3*(i+.5)),t,font=F(f.size,800 if b else 500),fill=fill,anchor='rm',**RT)
    return arr(p)
H1=txt([('צילמתם נוף מושלם',F(100),WH),('ומה הכתם הזה?',F(92),AM)])
H2=txt([('הוא חוזר',F(100),WH),('בכל תמונה',F(100),AM)])
H3=txt([('מצלמים ושואלים AI',F(92),WH),('מה עושים?',F(100),AM)])
Q=wrap([('יש לי כתם בכל התמונות.',0),('מה עושים?',0)],F(48),WH,(36,98,224,255),640)
AN=wrap([('אבק על החיישן',1),('ככה זה נראה כשהכתם חוזר',0),('באותו מקום בכל תמונה.',0),('קודם מנסים מפוח אוויר.',0),('לא ירד? מקלון ונוזל לחיישן.',1)],F(48),(24,28,36),(236,240,246,255),740)
def sheet():
    p=Image.new('RGBA',(852,1080)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,851,1200],56,fill=(255,255,255,255)); d.rounded_rectangle([376,22,476,32],5,fill=(200,204,212,255)); return arr(p)
SH=sheet()
def small(t):
    f=F(30,600); w=int(f.getlength(t,**RT))+40; p=Image.new('RGBA',(w,52)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,w-1,51],26,fill=(0,0,0,130)); d.text((w/2,26),t,font=f,fill=(235,238,243),anchor='mm',**RT); return arr(p)
DEMO=small('המחשה')
def dots(k):
    p=Image.new('RGBA',(170,84)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,169,83],38,fill=(236,240,246,255))
    for i in range(3): y=42-int(9*max(0,math.sin(k*9-i*.9))); d.ellipse([38+i*38,y-9,56+i*38,y+9],fill=(110,118,132))
    return arr(p)
S1=txt([('קודם מפוח אוויר',F(98),WH),('לפעמים זה מספיק',F(72),AM)])
S2=txt([('נשאר כתם?',F(98),WH),('טיפת נוזל על המקלון',F(76),AM)])
S3=txt([('ומעבר עדין',F(98),WH),('על החיישן',F(98),AM)])
C1=txt([('והשמיים',F(112),WH),('שוב נקיים',F(112),AM)])
def product():
    p=Image.new('RGBA',(860,860)); d=ImageDraw.Draw(p); d.rounded_rectangle([0,0,859,859],56,fill=(255,255,255,255)); q=Image.open(B+'img/swab.png').convert('RGB').resize((800,800),Image.LANCZOS); p.paste(q,(30,30)); return arr(p)
PC=product(); P1=txt([('מקלוני ניקוי לחיישן',F(86),WH),('הוזמן ונוסה בהצלחה',F(74),AM),('בוחרים מידה לפי החיישן',F(50,600),WH)])
U1=txt([('הכתובת להקלדה',F(56,600),WH)]); U2=pill('myripo.com/photo-store')
E1=txt([('אהבתם?',F(120),WH),('תעקבו אחרינו',F(92),AM),('לעוד תוכן מעניין',F(92),AM)])
import glob
CL={k:[cv2.imread(f) for f in sorted(glob.glob(f'fr/{k}_*.jpg'))] for k in('blow','drop','swab')}
T0=dict(b=1.7,a2=2.7,ph=2.9,scan=4.1,grow=5.3,q=6.0,dots=7.2,ans=8.0,blow=12.0,drop=14.1,swab=16.1,clean=18.2,prod=20.4,fol=24.2)
SCAN=(4.1,5.2); EXP=(5.3,5.9); TOT=26.6
yy=np.arange(H,dtype=np.float32)[:,None]
def clip(k,s,t,cap,e):
    c=CL[k]; f=c[min(int((t-s)*30),len(c)-1)]; u=(t-s)/2.2
    bg=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(108,192)),(0,0),9),(W,H)).astype(np.float32)*.42
    z=1.02+.07*u+.06*math.exp(-(t-s)*9); g=cv2.warpAffine(f,np.float32([[z,0,540-z*540],[0,z,450-z*450]]),(1080,900),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m=np.clip(np.minimum(np.arange(900)/50,(899-np.arange(900))/50),0,1)[:,None,None]; bg[330:1230]=bg[330:1230]*(1-m)+g*m
    over(bg,cap,540,1390,max(.02,back(sg(t,s+.05,s+.35)))); return bg
def pop(img,s,t,a,b_,x,y):
    if a<=t<b_: over(img,s,x,y,max(.02,back(sg(t,a,a+.3))) if t<a+.3 else 1,1-sg(t,b_-.15,b_))
def frame(t):
    D=T0
    if D['blow']<=t<D['drop']: img=clip('blow',D['blow'],t,S1,0)
    elif D['drop']<=t<D['swab']: img=clip('drop',D['drop'],t,S2,0)
    elif D['swab']<=t<D['clean']: img=clip('swab',D['swab'],t,S3,0)
    elif t>=D['prod']:
        img=zoom(A,1.15,540,700,540,700); img=cv2.resize(cv2.GaussianBlur(cv2.resize(img,(135,240)),(0,0),5),(W,H))*.5
        if t<D['fol']:
            over(img,PC,540,660+10*math.sin(t*2),max(.02,back(sg(t,D['prod'],D['prod']+.35)))); pop(img,P1,t,D['prod']+.3,D['fol'],540,1255); pop(img,U1,t,D['prod']+1.1,D['fol'],540,1450); pop(img,U2,t,D['prod']+1.2,D['fol'],540,1550)
        else: over(img,E1,540,900,max(.02,back(sg(t,D['fol'],D['fol']+.3))))
    elif t>=D['clean']:
        u=t-D['clean']; L,Rr=zoom(Ad,1.2-.08*u/2.2,SX,SY,540,620),zoom(A,1.2-.08*u/2.2,SX,SY,540,620); wx=-60+1200*sm(sg(u,.35,1.0)); m=np.clip((wx-xg)/14,0,1)[...,None]
        img=L*(1-m)+Rr*m; img+=(np.exp(-((xg-wx)/9)**2)*170*(u<1.05))[...,None]; img*=(1-.45*np.clip((yy-1150)/400,0,1))[...,None]; pop(img,C1,t,D['clean']+.7,D['prod'],540,1400); over(img,DEMO,150,1840)
    else:
        z=1+.035*t; ph=t>=D['b'] and t<D['a2']; img=zoom(Bd if ph else Ad,1.03 if t<D['ph'] else 1.03+.0*t,SX,SY,SX,SY)
        if t<D['ph']+.3:   # pulse ring around the speck
            k=(t*1.1)%1; r=60+70*k; ring=np.exp(-((rr-r)/3.5)**2)*(1-k)*235*(t>.35); img=img*(1-ring[...,None]/255)+ring[...,None]*np.float32([1,1,1])
        for a in(D['b'],D['a2']): img+=90*max(0,1-abs(t-a)/.09)
        sh=(.5*np.clip((yy-1050)/350,0,1))*(t<D['ph']+2.3); img*=(1-sh)[...,None]
        if t>=D['ph']:
            e=eo(sg(t,D['ph'],D['ph']+1.0)); q=sm(sg(t,*EXP)); k=.8+.2*e+.45*q; ang=(1-e)*15+1.1*math.sin(t*1.7)*(1-q)
            cx=540+(1-e)*640+(20*(1-q)); py=(SY+85)*(1-q)+960*q+(1-e)*1100+(1-q)*120
            M=cv2.getRotationMatrix2D((PW*SC/2,PH*SC/2),ang,k/SC); M[0,2]+=cx-PW*SC/2; M[1,2]+=py-PH*SC/2; M=M.astype(np.float32)
            mk=cv2.warpAffine(K,M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255; mk=mk[...,None]
            zz=1.12+.75*q; ins=zoom(Ad,zz,SX,SY,540+20*(1-q),SY+(10*q)); 
            if SCAN[0]<=t<SCAN[1]:
                by=SY-330+660*sm(sg(t,*SCAN)); d=yy-by; ins+=(np.exp(-(d/6)**2)*210+np.exp(-(np.maximum(-d,0)/80))*(d<0)*55)[...,None]
            if t>=SCAN[1]-.35: # found marker
                o=sg(t,SCAN[1]-.35,SCAN[1]-.1); R=sg(t,SCAN[1]-.35,SCAN[1]); rx=np.sqrt((xg-540-20*(1-q))**2+(yg-SY-10*q)**2); g=(np.exp(-((rx-(150-85*eo(R))*(1+.35*q))/4.5)**2)*o)[...,None]; ins=ins*(1-g)+g*np.float32(AM[::-1])
            dim=1-.5*sg(t,D['ph'],D['ph']+.8); img=img*dim*(1-mk)+ins*mk
            if t>=D['q']-.45: # answer sheet, clipped to the screen
                s=eo(sg(t,D['q']-.45,D['q'])); lay=img.copy(); y0=860+1000*(1-s); over(lay,SH,540,y0+540)
                if t>=D['q']: over(lay,Q,540+76,1000,max(.02,back(sg(t,D['q'],D['q']+.3))))
                if D['dots']<=t<D['ans']: over(lay,dots(t),540-300,1180)
                if t>=D['ans']: over(lay,AN,540-26,1310+30*(1-eo(sg(t,D['ans'],D['ans']+.3))),1,sg(t,D['ans'],D['ans']+.2))
                img=img*(1-mk)+lay*mk
            pf,pa=(PF,PA) if q<=0 else (PF0,PA0); f=cv2.warpAffine(pf,M,(W,H),flags=cv2.INTER_AREA); a=cv2.warpAffine(pa,M,(W,H),flags=cv2.INTER_AREA)[...,None]
            br=1-q
            img=img*(1-a)+f*a
        if t<D['b']: over(img,H1,540,1330)
        pop(img,H2,t,D['b'],D['ph'],540,1330); pop(img,H3,t,D['ph']+.2,D['grow'],540,1560); over(img,DEMO,150,1870)
    return np.clip(img,0,255).astype(np.uint8)
def audio():
    sr=44100;n=int(sr*TOT);o=np.zeros(n);rng=np.random.default_rng(5);bt=60/98
    f=lambda m:440*2**((m-69)/12)
    def add(s,t,g=1):
        i=int(t*sr); e=min(n,i+len(s)); 
        if i<n:o[i:e]+=s[:e-i]*g
    X=lambda d:np.arange(int(d*sr))/sr
    ch=[[48,52,55],[55,59,62],[57,60,64],[53,57,60]]
    for br in range(int(TOT/(4*bt))+1):
        c=ch[br%4];s=br*4*bt;x=X(4*bt); add(sum(np.sin(2*np.pi*f(m+12)*x) for m in c)*np.minimum(x/.3,1)*np.minimum((4*bt-x)/.3,1),s,.05)
        for k in range(8):
            x=X(.25);m=c[[0,2,1,2,0,1,2,1][k]]+24;add((np.sin(2*np.pi*f(m)*x)+.5*np.sin(4*np.pi*f(m)*x))*np.exp(-x/.11),s+k*bt/2,.075)
            x=X(.3);
            if k in(0,3,4,6):add(np.tanh(2*np.sin(2*np.pi*f(c[0]-12)*x))*np.exp(-x/.17),s+k*bt/2,.2)
            x=X(.05);add(rng.standard_normal(len(x))*np.exp(-x/.012),s+k*bt/2,.05)
        for k in(0,1.5,2):
            if s+k*bt>=1.4:x=X(.35);add(np.sin(2*np.pi*(50*x+3*(1-np.exp(-x*30))))*np.exp(-x*9),s+k*bt,.55)
        for k in(1,3):x=X(.2);add(rng.standard_normal(len(x))*np.exp(-x/.05),s+k*bt,.14)
    x=X(1.1);add(np.sin(2*np.pi*(500*x+450*x*x))*np.sin(np.pi*x/1.1)*(.6+.4*np.sin(2*np.pi*18*x)),SCAN[0],.13)
    for a in(1.7,2.7,5.0,6.0,8.0,20.4,21.6):x=X(.3);add((np.sin(2*np.pi*1320*x)+.5*np.sin(2*np.pi*1980*x))*np.exp(-x/.08),a,.17)
    x=X(.7);w=rng.standard_normal(len(x));w=np.convolve(w,np.ones(12)/12,'same');[add(w*np.sin(np.pi*x/.7)**2,z,.45) for z in(2.8,5.2,11.7,13.8,15.8,18.4,20.1)]
    o[-int(1.2*sr):]*=np.linspace(1,0,int(1.2*sr));o/=abs(o).max()*1.12
    with wave.open('a.wav','wb') as q:q.setnchannels(1);q.setsampwidth(2);q.setframerate(sr);q.writeframes((o*32767).astype('<i2').tobytes())
if sys.argv[1]=='test':
    fs=[cv2.resize(frame(float(x)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[2].split(',')]
    cv2.imwrite('sheet.jpg',np.vstack([np.hstack(fs[i:i+5]) for i in range(0,len(fs),5)]))
else:
    audio(); p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i a.wav -af loudnorm=I=-15:TP=-1.5 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 44100 -shortest -movflags +faststart sensor-scan-demo.mp4',shell=True,stdin=subprocess.PIPE)
    for i in range(int(TOT*FPS)):p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close();p.wait()
