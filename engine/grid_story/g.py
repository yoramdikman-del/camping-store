import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FD='/home/claude/camping-store/engine/brand/fonts/'; W,H,FPS=1080,1920,30
def F(n,s,w): f=ImageFont.truetype(FD+n+'[wght].ttf',s); f.set_variation_by_axes([w]); return f
A={'bike':dict(t='מה חסר לכם לרכיבת חורף?',bg=(32,42,38),ac=(198,255,0),cta='הכול מחכה לכם בחנות',mus=('/tmp/a1.mp3',0.0),st=[0,1.07,2.10,3.13,4.17,5.20,6.23],end=7.27,T=13.6,
 P=[('1005008202617438','m',None,'כפפות ארוכות'),('1005005343117188','m',None,'כובע פליז מתחת לקסדה'),('1005008625764011','m',None,'כיסוי לנעליים'),('1005007635018664','m',None,'פנס אחורי חכם'),('1005008147785122','m',None,'מעיל רכיבה חם'),('1005007868473890','m',None,'מעיל נגד רוח'),('4001360943237','m',(0,.15,1,.72),'מעיל גשם')]),
'photo':dict(t='מה חסר לכם לצילום בטלפון?',bg=(31,43,78),ac=(255,190,60),cta='הכול מחכה לכם בחנות',mus=('/tmp/a2.mp3',15.04),st=[0,1,2,3,4,5,6],end=7,T=13.5,
 P=[('1005010241212987','0',(0,.12,1,1),'מיקרופון אלחוטי'),('1005010157874815','1',(.26,.35,.91,1),'חצובה שנפתחת לבד'),('1005010639102921','5',(0,.27,1,.86),'תאורה מגנטית'),('1005007267801634','3',(.07,.23,.93,.9),'פילטר עם קליפס'),('1005006134380779','4',(0,.2,1,1),'סוללת גיבוי מגנטית'),('1005011609923941','3',None,'מקל סלפי וחצובה'),('1005008840499869','1',(0,.36,1,1),'ידית צילום לטלפון')]),
'camping':dict(t='מה חסר לכם לקפה בשטח?',bg=(24,54,44),ac=(255,138,31),cta='הכול מחכה לכם בחנות',mus=('/tmp/a3.mp3',22.53),st=[0,1.5,3,4.5,6,7.5,9],end=10.5,T=16.5,
 P=[('32795156149','m',None,'קומקום שטח'),('1005005191724799','0',None,'גזייה קומפקטית'),('1005005179079479','m',None,'ספל טיטניום'),('1005007956331310','m',None,'שולחן שטח מתקפל'),('1005005269300141','0',None,'מושב מתקפל'),('1005009946279356','m',None,'כוס תרמוס מטיטניום'),('1005006782010244','5',(0,.22,1,.9),'תרמוס שטח')])}
HB=(80,345,920,520); TS=296
TB=[(80+(2-i%3)*312,883+(i//3)*312,TS,TS) for i in range(6)]
SCENE={'1005007635018664','4001360943237','1005010157874815','1005010639102921','1005011609923941','1005008840499869','1005006782010244'}
def load(p):
    im=Image.open(f'im/{p[0]}/{p[1]}.jpg').convert('RGB')
    if p[0]=='1005006134380779': ImageDraw.Draw(im).rectangle((0,0,int(im.width*.42),int(im.height*.47)),fill=im.getpixel((5,int(im.height*.5))))
    if p[2]: w,h=im.size; b=p[2]; im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)))
    return im
def fit(im,w,h,cover,pad=0):
    s=(max if cover else min)(w/im.width,(h-pad)/im.height); r=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
    if cover: x=(r.width-w)//2;y=(r.height-h)//2; return r.crop((x,y,x+w,y+h))
    a=np.array(im); c=tuple(int(v) for v in np.median(np.concatenate([a[:, :3].reshape(-1,3),a[:,-3:].reshape(-1,3)]),0)); o=Image.new('RGB',(w,h),c); o.paste(r,((w-r.width)//2,(h-pad-r.height)//2)); return o
def mask(w,h,r):
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255); return m.resize((w,h),Image.LANCZOS)
def ctext(im,xy,t,f,fill):
    s=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(s).text((xy[0]+3,xy[1]+5),t,font=f,fill=(0,0,0,190),anchor='mm',direction='rtl'); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(7))); ImageDraw.Draw(im).text(xy,t,font=f,fill=fill,anchor='mm',direction='rtl')
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
class R:
    def __init__(s,k):
        c=s.c=A[k]; s.P=[load(p) for p in c['P']]; sc=[p[0] in SCENE for p in c['P']]
        s.hero=[fit(i,HB[2],HB[3],q,0 if q else 104) for i,q in zip(s.P,sc)]; s.tile=[fit(i,TS,TS,q) for i,q in zip(s.P,sc)]
        b=Image.new('RGBA',(W,H),c['bg']+(255,)); fs=84
        while F('Rubik',fs,900).getlength(c['t'],direction='rtl')>940: fs-=2
        ctext(b,(540,205),c['t'],F('Rubik',fs,900),(255,255,255)); ctext(b,(540,290),'רק מה שעבר את הסינון שלנו · קישורי שותפים',F('Heebo',36,700),c['ac'])
        d=ImageDraw.Draw(b); l=tuple(min(255,v+16) for v in c['bg'])
        for x,y,w,h in TB: d.rounded_rectangle((x,y,x+w,y+h),34,fill=l)
        s.b=b.convert('RGB'); s.hm=mask(HB[2],HB[3],34); s.tm=mask(TS,TS,34); s.lab=[s.pill(p[3]) for p in c['P']]
        z=Image.new('RGBA',(W,130),(0,0,0,0)); ctext(z,(540,60),c['cta'],F('Rubik',60,900),(255,255,255)); s.cta=z
    def pill(s,t):
        f=F('Heebo',46,800); w=int(f.getlength(t,direction='rtl'))+72; z=Image.new('RGBA',(w,84),(0,0,0,0)); d=ImageDraw.Draw(z); d.rounded_rectangle((0,0,w-1,83),42,fill=s.c['ac']+(255,)); d.text((w//2,42),t,font=f,fill=(16,20,20),anchor='mm',direction='rtl'); return z
    def frame(s,t):
        c=s.c; o=s.b.copy(); i=max(k for k,v in enumerate(c['st']) if t>=v-1e-6); u=t-c['st'][i]
        for j in range(i-(1 if u<.3 else 0)): o.paste(s.tile[j],TB[j][:2],s.tm)
        z=1+.035*min(u/2,1); w,h=HB[2:]; hz=s.hero[i].crop((int(w*(1-1/z)/2),int(h*(1-1/z)/2),w-int(w*(1-1/z)/2),h-int(h*(1-1/z)/2))).resize((w,h),Image.BILINEAR)
        if i==0 or u>=.2: o.paste(hz,HB[:2],s.hm)
        else:
            e=.9+.1*ease(u/.2); ww,hh=int(w*e),int(h*e); o.paste(hz.resize((ww,hh)),(HB[0]+(w-ww)//2,HB[1]+(h-hh)//2),s.hm.resize((ww,hh)))
        if i and u<.3:
            e=ease(u/.3); x,y,_,_=TB[i-1]; S=int(HB[3]+(TS-HB[3])*e); cx=540+(x+TS/2-540)*e; cy=HB[1]+HB[3]/2+(y+TS/2-HB[1]-HB[3]/2)*e; m=s.tile[i-1].resize((S,S)); o.paste(m,(int(cx-S/2),int(cy-S/2)),s.tm.resize((S,S)))
        L=s.lab[i]; dy=0 if i==0 else int(26*(1-ease(u/.25))); o.paste(L,((W-L.width)//2,HB[1]+HB[3]-108+dy),L)
        if t>=c['end']:
            e=ease((t-c['end'])/.35); z=s.cta.copy(); z.putalpha(z.getchannel('A').point(lambda v:int(v*e))); o.paste(z,(0,1510+int(20*(1-e))),z)
        return o
if __name__=='__main__':
    k,mode=sys.argv[1:3]; r=R(k); c=r.c
    if mode=='sheet':
        ts=[0,c['st'][1]+.12,c['st'][3]+.5,c['st'][5]+.5,c['T']-1]; o=Image.new('RGB',(5*360,640)); [o.paste(r.frame(t).resize((360,640)),(n*360,0)) for n,t in enumerate(ts)]; o.save(f'sh-{k}.jpg')
    elif mode=='still': r.frame(c['end']+1).save(f'story-{k}-button.jpg',quality=95)
    else:
        T=c['T'] if mode=='v' else c['end']+1.6; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-ss',str(c['mus'][1]),'-t',str(T),'-i',c['mus'][0],'-af',f'afade=t=in:d=0.04,loudnorm=I=-14:TP=-1.5:LRA=7,afade=t=out:st={T-1}:d=1','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-shortest','-movflags','+faststart',f'story-{k}-tmp.mp4'],stdin=subprocess.PIPE)
        for n in range(int(T*FPS)): p.stdin.write(r.frame(n/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; import os; os.rename(f'story-{k}-tmp.mp4',f'story-{k}-'+('music' if mode=='v' else 'part1')+'.mp4')
