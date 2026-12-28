import sys,math,json,subprocess,cv2,numpy as np
import render as R
from render import over,pose,pil,lines,seg,eio,eo,back,mixf,cl,head,body,Image,ImageDraw,ImageFilter,glow
W,H,FPS=1080,1920,30; A_='/home/claude/voice-studio/audio/'; wh=(255,255,255); ACC=(200,230,60); INK=(18,22,26)
dur=lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',A_+f+'.mp3']))
MODE,MD=sys.argv[1],sys.argv[2]
def cut(f,size):
    a=cv2.imread(f,-1); ys,xs=np.where(a[...,3]>60); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=size/max(a.shape[:2]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); return Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA))
RT=dict(direction='rtl',language='he')
def paste(im,p,cx,cy): im.alpha_composite(p,(int(cx-p.width/2),int(cy-p.height/2)))
BG=np.ones((H,W,3),np.float32)*np.array(INK[::-1],np.float32)+glow(540,950,520)*np.array([84,74,48],np.float32)*.8
if MODE=='chat':
    v1,v2=dur('reel-bike-hot-chat-1'),dur('reel-bike-hot-chat-2')
    P=dict(pump=('משאבה','b2/pumpv.png',(255,150,60)),bell=('פעמון','b1/bell.png',(240,205,70)),light=('פנס','b1/light.png',(110,190,255)),tool=('כלי כיס','bk/t5.png',(200,230,60)),sad=('אוכף','b2/saddle.png',(255,120,140)))
    MSG=[('pump','בוקר טוב! מי יוצא היום?'),('bell','דינג!'),('light','אני לא מתעורר לפני שש בערב.'),('tool','יש לי 16 כלים. מישהו צריך משהו? בבקשה?'),('bell','דינג!'),('pump','פעמון. די.'),('sad','קל לכם. עליי יושבים ארבע שעות.'),(None,'הבורג של הכידון עזב את הקבוצה'),('tool','סוף סוף. הרגע שלי הגיע.')]
    T=[]; t=1.5
    for i,(p,m) in enumerate(MSG):
        T.append(t); t+=.62+.036*len(m)+(.55 if i in(6,7) else 0)
    END=t+.5; TOT=END+max(3.6,v2+.5); V=[('reel-bike-hot-chat-1',.1),('reel-bike-hot-chat-2',END+.15)]
    T=[x+max(0,v1-2.9) for x in T]; END+=max(0,v1-2.9); TOT=END+max(3.6,v2+.5); V[1]=('reel-bike-hot-chat-2',END+.15)
    def av(k,s=112):
        n,f,c=P[k]; im=Image.new('RGBA',(s*2,s*2),(0,0,0,0)); ImageDraw.Draw(im).ellipse([0,0,s*2-1,s*2-1],fill=(238,240,236,255),outline=c,width=12); paste(im,cut(f,s*1.36),s,s); return im.resize((s,s),Image.LANCZOS)
    def wrap(d,t,f,w):
        o=[]; c=''
        for x in t.split(' '):
            if d.textlength((c+' '+x).strip(),font=f,**RT)>w: o.append(c); c=x
            else: c=(c+' '+x).strip()
        return o+[c]
    def bubble(k,t):
        d=ImageDraw.Draw(Image.new('L',(9,9))); f=body(50); 
        if k is None:
            f=body(42); w=int(d.textlength(t,font=f,**RT))+80; im=Image.new('RGBA',(W,110),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([540-w/2,12,540+w/2,92],40,fill=(120,40,40,255)); d.text((540,52),t,font=f,fill=wh,anchor='mm',**RT); return im
        L=wrap(d,t,f,640); nf=head(38); w=int(max([d.textlength(x,font=f,**RT) for x in L]+[d.textlength(P[k][0],font=nf,**RT)]))+80; h=78+66*len(L)+22; im=Image.new('RGBA',(W,h+16),(0,0,0,0)); d=ImageDraw.Draw(im); x1=W-190; d.rounded_rectangle([x1-w,0,x1,h],36,fill=(44,52,58,255)); d.polygon([(x1-30,0),(x1+22,0),(x1-6,34)],fill=(44,52,58,255)); d.text((x1-40,40),P[k][0],font=nf,fill=P[k][2],anchor='rm',**RT)
        for i,x in enumerate(L): d.text((x1-40,104+66*i),x,font=f,fill=wh,anchor='rm',**RT)
        im.alpha_composite(av(k),(W-160,0)); return im
    B=[bubble(k,m) for k,m in MSG]; HH=[b.height+16 for b in B]
    hd=Image.new('RGBA',(W,300),(0,0,0,0)); d=ImageDraw.Draw(hd); d.rectangle([0,0,W,270],fill=(30,36,40,255)); d.text((W-250,150),'הציוד של שישי',font=head(62),fill=wh,anchor='rm',**RT); d.text((W-250,215),'משאבה, פעמון, פנס, כלי כיס, אוכף ובורג',font=body(34),fill=(170,180,180),anchor='rm',**RT)
    d.ellipse([W-215,95,W-65,245],fill=ACC); d.ellipse([W-195,150,W-145,200],outline=INK,width=9); d.ellipse([W-132,150,W-82,200],outline=INK,width=9); d.line([(W-170,175),(W-152,137),(W-120,137),(W-107,175),(W-140,175),(W-152,137)],fill=INK,width=8); hd=pil(hd)
    HK=lines([('מה הציוד כותב',head(112),wh),('כשאתם ישנים?',head(112),ACC)]); BP=[pil(b) for b in B]
    EC=lines([('מי יעזוב',head(140),wh),('בפרק הבא?',head(140),ACC)]); E2=lines([('כתבו בתגובות',head(84),wh)],h=200)
    M_=R.pm(cv2.imread('bk/t5.png',-1)); M_=cv2.resize(M_,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC)
    base=np.ones((H,W,3),np.float32)*np.array([28,24,20],np.float32)
    def typing(img,k,y,t):
        im=Image.new('RGBA',(W,110),(0,0,0,0)); d=ImageDraw.Draw(im); x1=W-190; d.rounded_rectangle([x1-170,8,x1,96],36,fill=(44,52,58,255))
        for j in range(3): r=9+4*max(0,math.sin(t*10-j*.9)); d.ellipse([x1-125+j*42-r,52-r,x1-125+j*42+r,52+r],fill=(190,200,200))
        im.alpha_composite(av(k),(W-160,0)); over(img,pil(im),pose(pil(im),540,y+55,1))
    def scene(t):
        if t>=END:
            u=t-END; img=BG.copy(); over(img,M_,pose(M_,540,560+14*math.sin(u*2),.62*back(cl(u/.4)),4*math.sin(u*1.4),14*math.sin(u*1.6))); over(img,EC,pose(EC,540,1050,back(cl((u-.1)/.4))),cl((u-.1)/.2)); over(img,E2,pose(E2,540,1330,1),cl((u-.6)/.3)); return img
        img=base.copy(); n=sum(t>=x for x in T); y=0; Y=[]
        for h in HH: Y.append(y); y+=h
        tot=0
        for i in range(n): tot+=HH[i]*eo(cl((t-T[i])/.22))
        ny=MSG[n][0] if n<len(MSG) else None; ty=n<len(MSG) and ny and t>T[n]-.55; tot+=120 if ty else 0; off=max(0,tot-1290)
        for i in range(n):
            y=340+Y[i]-off
            if y>-300: e=back(cl((t-T[i])/.28)); over(img,BP[i],pose(BP[i],540+(1-e)*160,y+BP[i].shape[0]/2,1),cl((t-T[i])/.12))
        if ty: typing(img,ny,340+sum(HH[:n])-off,t)
        sh=0
        if t>=T[7]: q=max(0,1-(t-T[7])/.4); sh=14*q*math.sin(t*90)
        over(img,hd,pose(hd,540,150,1))
        if t<T[0]: a=1-seg(t,T[0]-.3,T[0]); img=img*(1-.0*a); over(img,HK,pose(HK,540,900,mixf(.7,1,back(cl(t/.35)))),a)
        if abs(sh)>.5: img=np.roll(img,int(sh),1)
        return img
    EV=dict(V=V,TOT=TOT,pop=T,boom=[T[7]],whoosh=[END-.1],mus=('bounce','C-G-Am-F',104),mv=.07)
elif MODE=='group':
    v1,v2=dur('reel-bike-hot-group-1'),dur('reel-bike-hot-group-2'); G0=v1+.3; G1=G0+7.5; TOT=G1+max(4.0,v2+.7)
    C=[('זה שמתקן','לכולם','bk/t5.png'),('זה שמאחר',"בגלל פנצ'ר",'b2/pump.png'),('זה שצועק','"משמאל!"','b1/bell.png'),('זה שקובע','לחמש בבוקר','b2/lightr.png'),('זה שתמיד','קר לו','b2/glov.png'),('זה עם','כל החטיפים','b2/bagr2.png'),('זה שמתלונן','על האוכף','b2/saddle.png'),('זה שנשאר','בלי מים','b2/cagered.png'),('זה שאומר','"עוד עלייה אחת"','b2/gps2.png'),('זה שמצטלם','בכל עצירה','b2/glas.png'),('זה שמביא','את הקפה','b2/finjan.png')]
    GOLD=10; ORG=(214,84,20)
    def card(k,a,b):
        g=k==GOLD; im=Image.new('RGBA',(960,1160),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([40,60,920,1130],70,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22))); d=ImageDraw.Draw(im); d.rounded_rectangle([40,40,920,1110],70,fill=(250,205,80) if g else (246,247,242),outline=(255,240,170) if g else ACC,width=14)
        if g:
            q=np.array(im); yy,xx=np.mgrid[0:1160,0:960]; b_=1+.16*np.sin((xx+yy)*.011)+.10*np.sin((xx-yy)*.02); m=(q[...,3]==255)&(q[...,2]<100); q[...,:3]=np.where(m[...,None],np.clip(q[...,:3]*b_[...,None],0,255),q[...,:3]).astype('u1'); im=Image.fromarray(q); d=ImageDraw.Draw(im)
        d.text((480,1040),'קלף הזהב' if g else 'קלף רגיל',font=head(44),fill=(120,70,0) if g else (150,158,150),anchor='mm',**RT)
        d.text((480,170),a,font=head(124),fill=INK,anchor='mm',**RT); fs=124
        while d.textlength(b,font=head(fs),**RT)>800: fs-=4
        d.text((480,315),b,font=head(fs),fill=(130,40,0) if g else ORG,anchor='mm',**RT); return pil(im)
    def prod(f):
        p=cut(f,660); 
        if p.height>560: p=p.resize((int(p.width*560/p.height),560),Image.LANCZOS)
        im=Image.new('RGBA',(p.width+80,p.height+90),(0,0,0,0)); z=Image.new('RGBA',im.size,(0,0,0,0)); z.paste((0,0,0,150),(46,62),p.split()[3]); im.alpha_composite(z.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(p,(40,30)); return pil(im)
    CD=[card(k,*c[:2]) for k,c in enumerate(C)]; PR=[prod(c[2]) for c in C]; TL=[-5,4,-3,6,-6,3,5,-4,2,-2,0]
    HK=lines([('מי זה מי',head(136),wh),('אצלכם בקבוצה?',head(112),ACC)]); GG=(255,205,80); H2=lines([('עצרו את הסרטון!',head(104),wh),('תפסו את הזהב',head(92),GG)],h=330); H3=lines([('תייגו אותו.',head(136),wh),('הוא יודע למה',head(116),GG)])
    RN=np.random.default_rng(8); ST=.2; N_=int((G1-G0)/ST)+1; seq=[]
    while len(seq)<N_:
        p=list(RN.permutation(10)); 
        if seq and p[0]==seq[-1]: p=p[::-1]
        seq+=p
    for g_ in(9,24): seq[g_]=GOLD
    bk_=[CD[0]*np.array([.55,.55,.55,1],np.float32)]
    def deck(img,i,x,y,s,rot,lift,yaw=0,a=1):
        M=pose(CD[i],x,y,s,rot,yaw); over(img,CD[i],M,a); r=math.radians(rot); over(img,PR[i],pose(PR[i],x-(125-20*lift)*s*math.sin(r),y+(125-20*lift)*s*math.cos(r),s*(1.02+.12*lift),rot*.4+3*lift,yaw*.6),a)
    def scene(t):
        img=BG.copy()
        for q,(rx,ry) in enumerate(((-9,34),(8,20))): 
            if t<G1: over(img,bk_[0],pose(bk_[0],540,1130+ry,.86,rx))
        if t<G0:
            u=(t%1.05)/1.05; i=[3,6,8,9,5,7,2][int(t/1.05)%7]; e=back(cl(u/.35)); deck(img,i,540+(1-eo(cl(u/.3)))*700,1130,.86,TL[i],.5*math.sin(math.pi*min(1,u*1.4)),mixf(-40,0,cl(u/.35)))
            over(img,HK,pose(HK,540,400,mixf(.7,1,back(cl(t/.35)))),1-seg(t,v1*.42,v1*.42+.15))
            if t>v1*.42: over(img,H2,pose(H2,540,400,back(cl((t-v1*.42)/.35))),cl((t-v1*.42)/.12))
        elif t<G1:
            n=int((t-G0)/ST); u=((t-G0)%ST)/ST; i=seq[n]; deck(img,i,540,1130,.86,TL[i],.35+.25*u); over(img,H2,pose(H2,540,400,1+.03*math.sin(t*9)))
        else:
            u=t-G1; g_=glow(540,1120,430); img+=g_*np.array([60,150,230],np.float32)*.8*cl((u-.25)/.4)*(.85+.15*math.sin(t*5))
            for j,i in enumerate((6,0)): e=back(cl((u-.08*j)/.4)); deck(img,i,540+(-1 if j==0 else 1)*300*e,1230,.50,(-12 if j==0 else 12)*e,0)
            e=back(cl((u-.25)/.45)); L_=eo(cl((u-.75)/.5)); deck(img,GOLD,540,1180,.70*e if e>0.01 else .01,2*math.sin(t*1.4),L_*(1+.15*math.sin(t*3)),8*math.sin(t*1.6),cl((u-.25)/.1))
            over(img,H3,pose(H3,540,420,mixf(.7,1,back(cl(u/.4)))),cl(u/.15))
        return img
    EV=dict(V=[('reel-bike-hot-group-1',.1),('reel-bike-hot-group-2',G1+.2)],TOT=TOT,pop=[G1+.3],tick=[G0+i*ST for i in range(N_-1)],boom=[G1,G1+.8],whoosh=[G0-.2,G1+.6],mus=('bounce','F-G-Em-Am',116),mv=.11)
else:
    v1,v2=dur('reel-bike-hot-pause-3'),dur('reel-bike-hot-pause-4'); G0=v1+.3; G1=G0+7.5; TOT=G1+max(4.0,v2+.7)
    C=[('המוסכניק','של הקבוצה','bk/t5.png'),('זה שמנפח','לכולם','b2/pump.png'),('זה ששומעים','מרחוק','b1/bell.png'),('זה שיוצא','רק בלילה','b2/lightr.png'),('היחיד','שלא קופא','b2/glov.png'),('זה עם','החטיפים','b2/bagr2.png'),('זה שמתלונן','על האוכף','b2/saddle.png'),('הכי מעוצב','בקבוצה','b2/cagered.png'),('זה שיודע','את הדרך','b2/gps2.png'),('הכי מגניב','בתמונות','b2/glas.png'),('אגדת','השבילים','b2/ratopen.png')]
    GOLD=10; ORG=(214,84,20)
    def card(k,a,b):
        g=k==GOLD; im=Image.new('RGBA',(960,1160),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([40,60,920,1130],70,fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22))); d=ImageDraw.Draw(im); d.rounded_rectangle([40,40,920,1110],70,fill=(250,205,80) if g else (246,247,242),outline=(255,240,170) if g else ACC,width=14)
        if g:
            q=np.array(im); yy,xx=np.mgrid[0:1160,0:960]; b_=1+.16*np.sin((xx+yy)*.011)+.10*np.sin((xx-yy)*.02); m=(q[...,3]==255)&(q[...,2]<100); q[...,:3]=np.where(m[...,None],np.clip(q[...,:3]*b_[...,None],0,255),q[...,:3]).astype('u1'); im=Image.fromarray(q); d=ImageDraw.Draw(im)
        d.text((480,775),'קלף הזהב' if g else 'אתם',font=head(58),fill=(120,70,0) if g else (110,118,112),anchor='mm',**RT)
        d.text((480,862),a,font=head(112),fill=INK,anchor='mm',**RT); d.text((480,996),b,font=head(112),fill=(130,40,0) if g else ORG,anchor='mm',**RT); return pil(im)
    def prod(f):
        p=cut(f,860); 
        if p.height>690: p=p.resize((int(p.width*690/p.height),690),Image.LANCZOS)
        im=Image.new('RGBA',(p.width+80,p.height+90),(0,0,0,0)); z=Image.new('RGBA',im.size,(0,0,0,0)); z.paste((0,0,0,150),(46,62),p.split()[3]); im.alpha_composite(z.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(p,(40,30)); return pil(im)
    CD=[card(k,*c[:2]) for k,c in enumerate(C)]; PR=[prod(c[2]) for c in C]; TL=[-5,4,-3,6,-6,3,5,-4,2,-2,0]
    HK=lines([('איזה רוכב אתם',head(116),wh),('בקבוצה?',head(130),ACC)]); GG=(255,205,80); H2=lines([('עצרו את הסרטון!',head(104),wh),('תפסו את הזהב',head(92),GG)],h=330); H3=lines([('מה יצא לכם?',head(120),wh),('שלחו לחבר',head(130),GG)])
    RN=np.random.default_rng(8); ST=.2; N_=int((G1-G0)/ST)+1; seq=[]
    while len(seq)<N_:
        p=list(RN.permutation(10)); 
        if seq and p[0]==seq[-1]: p=p[::-1]
        seq+=p
    for g_ in(9,24): seq[g_]=GOLD
    bk_=[CD[0]*np.array([.55,.55,.55,1],np.float32)]
    def deck(img,i,x,y,s,rot,lift,yaw=0,a=1):
        M=pose(CD[i],x,y,s,rot,yaw); over(img,CD[i],M,a); r=math.radians(rot); over(img,PR[i],pose(PR[i],x+(205+30*lift)*s*math.sin(r),y-(205+40*lift)*s*math.cos(r),s*(1.02+.12*lift),rot*.4+3*lift,yaw*.6),a)
    def scene(t):
        img=BG.copy()
        for q,(rx,ry) in enumerate(((-9,34),(8,20))): 
            if t<G1: over(img,bk_[0],pose(bk_[0],540,1130+ry,.86,rx))
        if t<G0:
            u=(t%1.05)/1.05; i=[0,4,5,6,2,3,7][int(t/1.05)%7]; e=back(cl(u/.35)); deck(img,i,540+(1-eo(cl(u/.3)))*700,1130,.86,TL[i],.5*math.sin(math.pi*min(1,u*1.4)),mixf(-40,0,cl(u/.35)))
            over(img,HK,pose(HK,540,400,mixf(.7,1,back(cl(t/.35)))),1-seg(t,v1*.42,v1*.42+.15))
            if t>v1*.42: over(img,H2,pose(H2,540,400,back(cl((t-v1*.42)/.35))),cl((t-v1*.42)/.12))
        elif t<G1:
            n=int((t-G0)/ST); u=((t-G0)%ST)/ST; i=seq[n]; deck(img,i,540,1130,.86,TL[i],.35+.25*u); over(img,H2,pose(H2,540,400,1+.03*math.sin(t*9)))
        else:
            u=t-G1; g_=glow(540,1120,430); img+=g_*np.array([60,150,230],np.float32)*.8*cl((u-.25)/.4)*(.85+.15*math.sin(t*5))
            for j,i in enumerate((6,0)): e=back(cl((u-.08*j)/.4)); deck(img,i,540+(-1 if j==0 else 1)*300*e,1230,.50,(-12 if j==0 else 12)*e,0)
            e=back(cl((u-.25)/.45)); L_=eo(cl((u-.75)/.5)); deck(img,GOLD,540,1180,.70*e if e>0.01 else .01,2*math.sin(t*1.4),L_*(1+.15*math.sin(t*3)),8*math.sin(t*1.6),cl((u-.25)/.1))
            over(img,H3,pose(H3,540,420,mixf(.7,1,back(cl(u/.4)))),cl(u/.15))
        return img
    EV=dict(V=[('reel-bike-hot-pause-3',.1),('reel-bike-hot-pause-4',G1+.2)],TOT=TOT,pop=[G1+.3],tick=[G0+i*ST for i in range(N_-1)],boom=[G1,G1+.8],whoosh=[G0-.2,G1+.6],mus=('electro','Dm-Bb-C-Am',126),mv=.11)
json.dump(EV,open(MODE+'_ev.json','w'))
def frame(n):
    img=scene(n/FPS); over(img,R.AI,pose(R.AI,170,1880,1),.8); return np.clip(img,0,255).astype(np.uint8)
if MD=='test' and len(sys.argv)>3:
    fs=[cv2.resize(frame(int(float(x)*30)),(290,516),interpolation=cv2.INTER_AREA) for x in sys.argv[3].split(',')]; cv2.imwrite(f'sh_{MODE}.jpg',np.hstack(fs))
elif MD=='test':
    ts=np.linspace(.4,EV['TOT']-.6,14); fs=[cv2.resize(frame(int(x*30)),(290,516),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite(f'sh_{MODE}.jpg',np.vstack([np.hstack(fs[:7]),np.hstack(fs[7:])]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {MODE}_v.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(EV['TOT']*FPS)): p.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
