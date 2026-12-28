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
else:
    v1,v2=dur('reel-bike-hot-pause-1'),dur('reel-bike-hot-pause-2'); G0=v1+.25; G1=G0+7.2; TOT=G1+max(3.4,v2+.6)
    C=[('המוסכניק','של הקבוצה','bk/t5.png'),('זה שמנפח','לכולם','b2/pumpv.png'),('זה ששומעים','מרחוק','b1/bell.png'),('זה שיוצא','רק בלילה','b1/light.png'),('היחיד','שלא קופא','b1/vest2.png'),('זה עם','החטיפים','b2/bagr2.png'),('זה שמתלונן','על האוכף','b2/saddle.png'),('הכי מעוצב','בקבוצה','b2/cagered.png'),('הצלם','הרשמי','b2/tripod.png'),('זה שבא','מוכן לכול','b2/ratclosed.png')]
    def card(a,b,f):
        im=Image.new('RGBA',(900,1090),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([10,10,890,1080],70,fill=(246,247,242),outline=ACC,width=12); d.text((450,92),'אתם',font=head(64),fill=(110,118,112),anchor='mm',**RT); p=cut(f,600); 
        if p.width>760: p=p.resize((760,int(p.height*760/p.width)))
        paste(im,p,450,455); d.text((450,840),a,font=head(108),fill=INK,anchor='mm',**RT); d.text((450,968),b,font=head(108),fill=(214,84,20),anchor='mm',**RT); return pil(im)
    CD=[card(*c) for c in C]; HK=lines([('איזה רוכב אתם',head(116),wh),('בקבוצה?',head(130),ACC)]); H2=lines([('עצרו את הסרטון!',head(104),ACC)],h=200); H3=lines([('מה יצא לכם?',head(120),wh),('שלחו לחבר',head(130),ACC)])
    seq=[]; k=0; RN=np.random.default_rng(5)
    while len(seq)<80: p=RN.permutation(10); seq+=list(p if not seq or p[0]!=seq[-1] else p[::-1])
    ST=.1667
    def scene(t):
        img=BG.copy()
        if t<G0:
            over(img,HK,pose(HK,540,430,mixf(.7,1,back(cl(t/.35)))))
            i=int(t/.9)%10; u=(t%.9)/.9; e=back(cl(u/.35)); over(img,CD[i],pose(CD[i],540,1130,.80*mixf(.92,1,e),0,mixf(-35,0,cl(u/.35))))
        elif t<G1:
            n=int((t-G0)/ST); over(img,CD[seq[n]],pose(CD[seq[n]],540,1130,.92)); s=1+.03*math.sin(t*9); over(img,H2,pose(H2,540,380,s))
        else:
            u=t-G1
            for j,i in enumerate((6,3,0)): e=back(cl((u-.1*j)/.4)); over(img,CD[i],pose(CD[i],540+(j-1)*290*e,1200+abs(j-1)*40,.52,(j-1)*9*e))
            over(img,H3,pose(H3,540,500,mixf(.7,1,back(cl(u/.4)))),cl(u/.15))
        return img
    EV=dict(V=[('reel-bike-hot-pause-1',.1),('reel-bike-hot-pause-2',G1+.2)],TOT=TOT,pop=[],tick=[G0+i*ST for i in range(int((G1-G0)/ST))],boom=[G1],whoosh=[G0-.2],mus=('electro','Dm-Bb-C-Am',126),mv=.11)
json.dump(EV,open(MODE+'_ev.json','w'))
def frame(n):
    img=scene(n/FPS); over(img,R.AI,pose(R.AI,170,1880,1),.8); return np.clip(img,0,255).astype(np.uint8)
if MD=='test':
    ts=np.linspace(.4,EV['TOT']-.6,14); fs=[cv2.resize(frame(int(x*30)),(290,516),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite(f'sh_{MODE}.jpg',np.vstack([np.hstack(fs[:7]),np.hstack(fs[7:])]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {MODE}_v.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(EV['TOT']*FPS)): p.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
