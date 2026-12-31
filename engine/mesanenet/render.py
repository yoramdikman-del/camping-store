import sys; sys.path.insert(0,'/home/claude/brand/camping')
import numpy as np,cv2,json,subprocess
from PIL import Image,ImageDraw,ImageFilter
from kit import head,body
W,H=1080,1920; J=json.load(open('beats.json'));B=J['B'];REV,CTA,END=J['REV'],J['CTA'],J['END'];B2=J['B2']
cl=lambda x,a=0,b=1:min(b,max(a,x)); E=lambda x:(lambda k:k*k*(3-2*k))(cl(x)); O=lambda x:1-(1-cl(x))**3; L=lambda a,b,k:a+(b-a)*k
RED=np.array([255,38,22.]);WH=np.array([225,235,255.])
def pm(n):
    a=np.array(Image.open(f'c_{n}.png').convert('RGBA')).astype(np.float32)
    al=a[...,3]; al[al<18]=0
    a[...,:3]*=al[...,None]/255; return a
SP={n:pm(n) for n in('ring1','ring2','hero','coospo','bar','magene','blalion','west','trap','front0','front1','front2')}
# איפה נמצאת הנורה בכל צילום (יחסית למרכז) וגודל ההילה
GL=dict(ring1=(0,0,1.),ring2=(0,0,.95),hero=(-.33,.20,.8),coospo=(0,-.30,.65),bar=(.08,.0,.9),magene=(0,-.32,.65),blalion=(0,0,.5),west=(.08,0,.95),trap=(0,0,1.0),front0=(-.35,.30,.7),front1=(-.36,.36,.7),front2=(-.33,.2,.7))
FIVE=['ring1','ring2','west','coospo','hero']
rng=np.random.default_rng(11)
# --- הרכב: 60 פנסים. 5 קדמיים, 55 אחוריים. הסדר בקיר אקראי, הנפילות לפי המספרים מהבדיקה
kinds=['front0','front1','front2','front0','front1']+FIVE+[]
fill=['ring1','bar','ring2','magene','west','coospo','ring2','blalion','ring1','bar','ring2','bar','hero']
kinds+= [fill[i%len(fill)] for i in range(50)]
stage=[1]*5+[9]*5+[2]*23+[3]*14+[4]*4+[5]*9; stage[9]=9
order=rng.permutation(60); NC=6
def grid(n,cols,x0,x1,y0,y1): 
    rows=-(-n//cols); o=[]
    for i in range(n):
        r=i//cols; m=cols if r<rows-1 else n-cols*(rows-1); c=i%cols; w=(x1-x0)/cols; o.append(((x0+x1)/2+(c-(m-1)/2)*w,y0+(r+.5)*(y1-y0)/rows,min(w*.88,(y1-y0)/rows*(1.0 if cols<4 else .97))))
    return o
Lt=[dict(k=kinds[i],s=stage[i],slot=int(order[i]),t=None,ph=rng.uniform(0,6),rot=rng.uniform(-9,9)) for i in range(60)]
# זמני נפילה על הפעימות
def beats(a,b,n): return list(np.interp(np.linspace(a,b,n),np.arange(48),B))
def drop(s,a,b,rev=False):
    q=[l for l in Lt if l['s']==s]; q.sort(key=lambda l:rng.random())
    for l,t in zip(q,beats(a,b,len(q))): l['t']=t
drop(1,4.0,7.0);drop(2,9.0,15.2);drop(3,18.0,23.2);drop(4,26.0,29.0);drop(5,33.0,38.0)
fin=[l for l in Lt if l['s']==9]
for l,b in zip([fin[1],fin[3],fin[0],fin[2]],(43,44.5,46,47)): l['t']=float(np.interp(b,np.arange(48),B))
fin[4]['t']=99
json.dump(sorted(l['t'] for l in Lt if l['t']<50),open('cues.json','w'))
# --- סידורים: אחרי כל שלב הנשארים מתקרבים וגדלים
Y0,Y1=640,1740
LAY=[(0,60,6),(B[16]-.02,32,5),(B[24],18,4),(B[30],14,3),(B[39],5,2)]
def layout(after,cols):
    q=[l for l in Lt if l['t']>after]; q.sort(key=lambda l:l['slot']); g=grid(len(q),cols,58,1022,Y0-(0 if cols>2 else -10),Y1+(12 if cols<4 else 0)); return {id(l):p for l,p in zip(q,g)}
P=[(0.,layout(-1,7)),(B[16],layout(B[15]+.25,5)),(B[24],layout(B[23]+.2,4)),(B[30],layout(B[29]+.1,3)),(B[39],layout(B[38]+.1,2))]
def pos(l,t):
    p=P[0][1][id(l)]
    for t0,m in P[1:]:
        if id(l) in m and t>t0: k=O((t-t0)/.42); q=m[id(l)]; p=tuple(L(a,b,k) for a,b in zip(p,q))
    return p
# --- רקע: מוסך חשוך עם רצפה רטובה
yy,xx=np.mgrid[:H,:W].astype(np.float32); FL=1700
base=np.zeros((H,W,3),np.float32); base[:]=(9,10,13); base+= (np.exp(-((xx-W/2)/620)**2-((yy-1000)/620)**2)*13)[...,None]*np.array([1.2,.8,.85]); wn=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)*2.2; base+=wn[...,None]
def glow_acc(G,x,y,r,c,a):   # הילות בקנה מידה 1/6
    s=6; R=int(r/s*2.3)+1; cx,cy=x/s,y/s; x0,x1=max(0,int(cx-R)),min(W//s,int(cx+R)+1); y0,y1=max(0,int(cy-R)),min(H//s,int(cy+R)+1)
    if x0>=x1 or y0>=y1: return
    Y,X=np.mgrid[y0:y1,x0:x1]; d=((X-cx)**2+(Y-cy)**2)/(r/s)**2; G[y0:y1,x0:x1]+=(a*(.55*np.exp(-d*1.4)+.45*np.exp(-d*7)))[...,None]*c
def comp(fr,sp,cx,cy,size,rot,on,blur=0,al=1.):
    h,w=sp.shape[:2]; s=size/420; r=rot*np.pi/180; c,sn=np.cos(r)*s,np.sin(r)*s; bw=int((abs(w*c)+abs(h*sn))/2+blur+3); bh=int((abs(w*sn)+abs(h*c))/2+blur+3)
    x0,x1=max(0,int(cx)-bw),min(W,int(cx)+bw); y0,y1=max(0,int(cy)-bh),min(H,int(cy)+bh)
    if x0>=x1 or y0>=y1: return
    M=np.float32([[c,-sn,cx-x0-(c*w/2-sn*h/2)],[sn,c,cy-y0-(sn*w/2+c*h/2)]]); p=cv2.warpAffine(sp,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if s<.5 else cv2.INTER_LINEAR)
    if blur>2: p=cv2.blur(p,(1,int(blur)|1))
    rgb=p[...,:3]
    if on<1: g=rgb.mean(2,keepdims=True); rgb=rgb*on+(g*.30)*(1-on)
    a=p[...,3:]/255*al; fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-a)+rgb*al
def tx(items):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh); he=dict(direction='rtl',language='he')
    for (t,x,y,f,c,an) in items: d.text((x,y+4),t,font=f,fill=255,anchor=an,**he)
    sh=sh.filter(ImageFilter.GaussianBlur(13)); im.putalpha(sh.point(lambda v:min(255,int(v*1.5)))); d=ImageDraw.Draw(im)
    for (t,x,y,f,c,an) in items: d.text((x,y),t,font=f,fill=c,anchor=an,**he)
    a=np.array(im).astype(np.float32); return a
w_=(255,255,255);am=(255,170,60);C=W/2;Y=290
RULE=[(B[4]-.12,B[8],tx([('פנס קדמי? לא בשבילנו',C,Y,head(82),w_,'ma')])),
(B[8],B[16],tx([('פחות מ-1,000 רכישות? יורד',C,Y,head(74),w_,'ma')])),
(B[16],B[24],tx([('דירוג נמוך, או מעט ביקורות? יורד',C,Y+6,head(62),w_,'ma')])),
(B[24],B[31],tx([('לא חנות על שם המותג? יורד',C,Y,head(72),w_,'ma')])),
(B[31],B[39],tx([('ומי מהם כבר אצלנו בחנות?',C,Y,head(74),w_,'ma')])),
(B[39],B[42]+.1,tx([('נשארו חמישה',C,Y,head(110),w_,'ma')])),
(B[42]+.1,REV-.02,tx([('ומי האחרון?',C,Y,head(110),w_,'ma')]))]
OP=[(0.,J['IN'][4],tx([('נכנסתם לחנות',C,Y-14,head(104),w_,'ma'),('וראיתם המון מוצרים?',C,Y+112,head(88),w_,'ma')])),
(J['IN'][4],J['IN'][8],tx([('איך תבחרו',C,Y-14,head(104),am,'ma'),('מה הכי מתאים לכם?',C,Y+112,head(94),am,'ma')])),
(J['IN'][8],B[4]-.12,tx([('בדיוק בשביל זה',C,Y-20,body(62),w_,'ma'),('יצרנו את המסננת',C,Y+56,head(104),am,'ma'),('מה טוב, ומה הכי נרכש',C,Y+186,body(60),w_,'ma')]))]
_r=np.random.default_rng(5); _o=_r.permutation(60)
for n_,i_ in enumerate(_o): Lt[i_]['on']=-1. if n_<20 else .12+(J['IN'][8]-.2)*(n_-20)/40
SIG=tx([('המסננת',C,Y+250,body(44),(255,255,255,255),'ma')])
NUM={}
def num(n):
    if n not in NUM: NUM[n]=tx([(str(n),C,Y+100,head(190),am if n<=5 else w_,'ma')])
    return NUM[n]
DISC=tx([('הבדיקה: העמוד הראשון בחיפוש, 29.12.26. תמונות הקיר להמחשה.',C,Y+276,body(32),(225,225,225),'ma')])
def put(fr,l,k,s=1.,cy=Y+90):
    if k<=0: return
    if abs(s-1)>.003: l=cv2.warpAffine(l,np.float32([[s,0,W/2*(1-s)],[0,s,cy*(1-s)]]),(W,H))
    a=l[150:1300,:,3:]/255*k; fr[150:1300]=fr[150:1300]*(1-a)+l[150:1300,:,:3]*a
hp=np.array(Image.open('img/1005007635018664.jpg').convert('RGB')).astype(np.float32)
def heroimg():
    s=1240/800; a=cv2.resize(hp,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(a,(0,0),2.2); a=np.clip(a*1.5-b*.5,0,255)
    
    o=np.zeros((1240,1240,4),np.float32); o[...,:3]=a; m=np.minimum(np.minimum(np.arange(1240),np.arange(1240)[::-1])/260,1); m=m*m*(3-2*m); o[...,3]=255*m[:,None]*np.minimum(1,m[None]*1.6+.25); yq,xq=np.mgrid[:1240,:1240]; kk=np.clip((np.hypot(np.maximum(0,xq-60)/480.,np.maximum(0,yq-30)/290.)-.8)/.5,0,1); o[...,3]*=kk*kk*(3-2*kk); o[...,:3]*=o[...,3:]/255; return o
HI=heroimg()
def _h():
    s=1240/800; a=cv2.resize(hp,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(a,(0,0),2.2); a=np.clip(a*1.5-b*.5,0,255); al=cv2.resize(np.array(Image.open('hero_full.png'))[...,3].astype(np.float32),(1240,1240),interpolation=cv2.INTER_CUBIC); al=np.clip((al-70)/150,0,1)*255
    al[:300,:560]=0
    bk=a.copy(); bk[:330,:520]=cv2.GaussianBlur(a[330:660,:520][::-1],(0,0),14); w_=np.clip((np.hypot(np.maximum(0,xx[:1240,:1080].max()*0+np.mgrid[:1240,:1240][1]-400)/140.,np.maximum(0,np.mgrid[:1240,:1240][0]-240)/100.)),0,1)[...,None]; bk=bk*(1-w_)+a*w_
    A=np.zeros((1240,1240,4),np.float32); A[...,:3]=bk; A[...,3]=255; C_=np.zeros_like(A); C_[...,:3]=a*al[...,None]/255; C_[...,3]=al; return A,C_
HB,HC=_h()
H1=tx([('פנס זנב חכם של ROCKBROS',C,Y-6,head(72),w_,'ma'),('הדירוג הגבוה מבין החמישה: 98.1% חיובי',C,Y+94,body(50),am,'ma'),('מעל 6,800 רכישות',C,Y+160,body(50),am,'ma')])
def cta():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); he=dict(direction='rtl',language='he')
    b=tx([('כתבו בתגובה',C,Y-24,body(58),w_,'ma'),('ונשלח לכם קישור לפנס שנשאר',C,Y+196,body(54),w_,'ma'),('מה נעביר במסננת בפעם הבאה?',C,Y+274,head(56),am,'ma'),('אהבתם? תעקבו אחרינו לעוד תוכן מעניין',C,Y+352,body(47),w_,'ma')])
    d.rounded_rectangle([C-235,Y+50,C+235,Y+186],36,fill=(255,60,36)); d.text((C,Y+115),WORD,font=head(104),fill=(255,255,255),anchor='mm',**he)
    a=Image.fromarray(b.astype(np.uint8)); a.alpha_composite(im); return np.array(a).astype(np.float32)
WORD='גחלת'; CT=cta()
vg=1-.38*np.clip((np.hypot((xx-W/2)/W*1.05,(yy-H/2)/H)-.36)/.5,0,1)[...,None]; top=(1-.55*np.clip(1-np.arange(H)/640,0,1))[:,None,None].astype(np.float32)
beat_env=lambda t:max([0]+[np.exp(-(t-b)*9) for b in B+B2 if 0<=t-b<.5])
GROUP=False
FX0,FX1,FY1=34,1046,1800
def fy0(t): return 606 if t<REV else L(L(606,556,O((t-REV)/.3)),712,E((t-CTA+.1)/.45)) if not GROUP else 606
def rr(y0,pad=0):
    m=np.zeros((H,W),np.uint8); a,b,c,d,r=FX0+pad,int(y0)+pad,FX1-pad,FY1-pad,46-pad
    cv2.rectangle(m,(a+r,b),(c-r,d),255,-1); cv2.rectangle(m,(a,b+r),(c,d-r),255,-1)
    for x,y in((a+r,b+r),(c-r,b+r),(a+r,d-r),(c-r,d-r)): cv2.circle(m,(x,y),r,255,-1,cv2.LINE_AA)
    return m
_fc={}
def fmask(y0):
    k=int(round(y0))
    if k not in _fc:
        if len(_fc)>6: _fc.clear()
        o=rr(k).astype(np.float32)/255; i=rr(k,9).astype(np.float32)/255; hl=np.clip(cv2.GaussianBlur(i,(0,0),1.2)-cv2.GaussianBlur(rr(k,13).astype(np.float32)/255,(0,0),1.2),0,1); gl=cv2.GaussianBlur(o,(0,0),26)*(1-o); _fc[k]=(o[...,None],i[...,None],hl[...,None],gl[...,None])
    return _fc[k]
def framed(inside,t,be):
    o,i,hl,gl=fmask(fy0(t)); out=base*.55+gl*np.array([120,24,16])*(.45+.5*be)
    bez=np.array([44,46,54.]); fr=out*(1-o)+bez*(o-i)+inside*i; return fr+hl*np.array([255,120,90])*(.35+.4*be)
def shadow(fr,sp,x,y,size,rot,k):   # צל שנופל על המסך ועל המסגרת
    if k<.03: return
    s=sp.copy(); s[...,:3]=0; q=np.zeros((H//4,W//4,4),np.float32); h,w=sp.shape[:2]; z=size/420/4; r=rot*np.pi/180; c,sn=np.cos(r)*z,np.sin(r)*z; ox,oy=(x+90*k)/4,(y+150*k)/4
    m=cv2.warpAffine(sp[...,3],np.float32([[c,-sn,ox-(c*w/2-sn*h/2)],[sn,c,oy-(sn*w/2+c*h/2)]]),(W//4,H//4),flags=cv2.INTER_AREA); m=cv2.GaussianBlur(m,(0,0),2+6*min(1,k)); fr*=1-cv2.resize(m,(W,H))[...,None]/255*.62*min(1,k*2)
def wall(t,shade=1.):
    fr=base.copy()*1.5; G=np.zeros((H//6,W//6,3),np.float32); G2=np.zeros_like(G); be=beat_env(t); alive=0; dr=[]; out=[]
    for l in Lt:
        if t<l['on']: continue
        x,y,w=pos(l,min(t,l['t'])); size=min(w,340); a=t-l['t']; k=l['k']; gx,gy,gr=GL[k]; col=WH if k[:5]=='front' else RED
        ap=t-l['on']; size*=1+.55*np.exp(-ap*14)*(l['on']>0)
        fl=1.; rot=l['rot']*(.5 if size>250 else 1)+1.6*np.sin(t*1.7+l['ph']); z=0.; bl=0; on=1.
        if a<0:
            alive+=1
            for p0 in l.get('pop',()):          # יציאה מהמסך וחזרה למקום
                u=(t-p0)/l['pd']
                if 0<u<1: z=max(z,np.sin(np.pi*u)**.8*l['pz'])
            if z>0: x=L(x,W/2+(x-W/2)*1.06,z); y-=30*z; rot+=10*z*np.sin(l['ph']*3); size*=1+z; fl=1+.35*z
        else:
            on=(1. if int(a*28)%2==0 else .2) if a<.09 else .34; b_=max(0,a-.05); q=b_/.60
            if q>=1.02: continue
            if l['fly']: s_=1/(1-.86*min(1,q)**1.25); dx,dy=l['dir']; x+=dx*(s_-1)*150; y+=dy*(s_-1)*150+900*b_**2; size*=s_; bl=(s_-1)*7; z=min(1.6,(s_-1)*.5)
            else: x+=np.sin(l['ph']*9)*260*b_; y+=-520*b_+.5*6800*b_**2; size*=1+1.5*b_; z=.25+1.3*b_; bl=max(0,-520+6800*b_)/30*.5
            rot+=np.sin(l['ph']*5)*300*b_
        (out if z>.02 else dr).append((z,x,y,size,rot,on,bl,k,col,gx,gy,gr,fl))
    out.sort(key=lambda d:d[0])
    def lit(GG,D):
        for (z,x,y,size,rot,on,bl,k,col,gx,gy,gr,fl) in D:
            r=rot*np.pi/180; X=x+(gx*np.cos(r)-gy*np.sin(r))*size; YY=y+(gx*np.sin(r)+gy*np.cos(r))*size; glow_acc(GG,X,YY,size*.78*gr,col,on*fl*(.42+.16*be)*(1 if z<.02 else .8))
    lit(G,dr); g=cv2.resize(G,(W,H),interpolation=cv2.INTER_LINEAR); fr+=g*.62
    for (z,x,y,size,rot,on,bl,k,col,gx,gy,gr,fl) in dr: comp(fr,SP[k],x,y,size,rot,min(1,on*(.35+.65*min(1,fl))),bl)
    fr+=g*.26; fr=framed(fr*shade,t,be)
    for d in out:
        (z,x,y,size,rot,on,bl,k,col,gx,gy,gr,fl)=d
        shadow(fr,SP[k],x,y,size,rot,min(1.2,z)); comp(fr,SP[k],x,y,size,rot,on if on<.9 else 1,bl)
    lit(G2,out); fr+=cv2.resize(G2,(W,H),interpolation=cv2.INTER_LINEAR)*.30
    return fr,alive

_z=np.random.default_rng(21)
for n_,l_ in enumerate(sorted(Lt,key=lambda q:q['t'])):
    x_,y_,_w=(P[0][1] if 1 else 0)[id(l_)]; l_['fly']=(n_%4!=3) or l_['s']==9; d_=np.array([(x_-W/2)/420+_z.uniform(-.35,.35),(y_-1150)/620+_z.uniform(-.3,.2)]); l_['dir']=d_/max(.55,np.hypot(*d_))*1.25; l_['pop']=[]; l_['pd']=.46; l_['pz']=.62

for n_,l_ in enumerate(fin): l_['pop']=[float(np.interp(39.6+n_*.62,np.arange(48),B))]; l_['pz']=.72
def frame(t):
    TXT=[]; add=lambda *a:TXT.append(a)
    if t<REV:
        fr,n=wall(t)
        if t<B[4]-.12: 
            for a_,b_,l_ in OP:
                if a_<=t<b_: add(l_,(1 if a_==0 else E((t-a_)/.09))*(1-E((t-b_+.09)/.09)),1+.09*(1-O((t-a_)/.2))*(a_>0))
            if t>=B[4]-1.9: add(DISC,E((t-B[4]+1.9)/.15)*(1-E((t-B[4]+.24)/.12))*.95,1)
        else:
            for a,b,l in RULE:
                if a<=t<b: add(l,E((t-a)/.09)*(1-E((t-b+.08)/.08)),1+.10*(1-O((t-a)/.18)))
            last=max([-9]+[l['t'] for l in Lt if l['t']<=t]); add(num(n),1,1+.13*np.exp(-(t-last)*13),Y+200)
        
        if t>REV-.09: fr*=.05; TXT=[]
    else:
        q=t-REV; be=beat_env(t); cy=1150+95*E((t-CTA+.1)/.5); s=1.10+.06*np.exp(-q*4); po=O(q/.42); bo=1+.10*np.sin(np.pi*cl(q/.55))
        aff=lambda im,z,dx=0,dy=0: cv2.warpAffine(im,np.float32([[z,0,W/2+12+dx-620*z],[0,z,cy+dy-620*z]]),(W,H))
        h=aff(HB,s); ins=base*1.2*(1-h[...,3:]/255)+h[...,:3]*(.62+.08*be); fr=framed(ins,t,be)
        z=s*(1+.075*po)*bo; m=aff(HC[...,3],z,70*po,95*po); m=cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),9); fr*=1-cv2.resize(m,(W,H))[...,None]/255*.6*po
        c=aff(HC,z); fr=fr*(1-c[...,3:]/255)+c[...,:3]*(1.04+.10*be)
        G=np.zeros((H//6,W//6,3),np.float32); glow_acc(G,W/2+12-330*z,cy+45*z,430,RED,.5+.25*be+1.8*np.exp(-q*5)); fr+=cv2.resize(G,(W,H))*.55
        if t<CTA: add(H1,E((q-.12)/.12)*(1-E((t-CTA+.1)/.1)),1+.12*(1-O((q-.12)/.25)))
        else: add(CT,E((t-CTA)/.12),1+.08*(1-O((t-CTA)/.22)))
        fr+=np.array([255,190,170])*np.exp(-q*11)
    fr=np.clip(fr,0,255)*(.72+.28*vg)*(.6+.4*top)
    for a in TXT: put(fr,*a)
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    prev=[float(a) for a in sys.argv[1:]]
    if prev:
        I=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in prev]; I+=[I[0]*0]*(-len(I)%7); Image.fromarray(np.vstack([np.hstack(I[i:i+7]) for i in range(0,len(I),7)])).save('q.jpg',quality=90)
    else:
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i m.wav -c:v libx264 -preset slow -b:v 7M -maxrate 9M -bufsize 14M -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart mesanenet-lights.mp4",shell=True,stdin=-1)
        for i in range(int(END*30)): p.stdin.write(frame(i/30).tobytes())
        p.stdin.close(); p.wait()
