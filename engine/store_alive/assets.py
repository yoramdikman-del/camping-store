import cv2,numpy as np
D='/home/claude/repos/ps/media/'
im=cv2.imread(D+'1005011609923941/img_04.jpg')
m=np.zeros(im.shape[:2],np.uint8); m[1200:1560,820:830]=255; m[1200:1570,784:866][360:]=255
im=cv2.inpaint(im,m,5,cv2.INPAINT_TELEA).astype(np.float32)
bg=np.repeat(np.median(im[:,1540:1596],1,keepdims=True),1600,1); lum=im.mean(2); bl=bg.mean(2)
def fill(a,area):   # סגירת חורים קטנים (הברקות ואותיות)
    b=(a<.6).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b,connectivity=4)
    for i in range(1,n):
        if s[i,4]<area: a[l==i]=np.maximum(a[l==i],1)
    return a
al=np.clip((bl-lum-14)/52,0,1)
def rgba(a,x0,y0,x1,y1,up=2):
    a=a[y0:y1,x0:x1]; r=im[y0:y1,x0:x1]; b=bg[y0:y1,x0:x1]; k=np.maximum(a,.3)[...,None]
    r=np.where(a[...,None]>.98,r,np.clip((r-(1-k)*b)/k,0,255)); p=np.dstack([r*a[...,None],a*255]).astype(np.float32)
    p=cv2.resize(p,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC); p=np.clip(p,0,255); b=cv2.GaussianBlur(p[...,:3],(0,0),2)
    p[...,:3]=np.clip(p[...,:3]+.5*(p[...,:3]-b),0,255); p[...,:3]=np.minimum(p[...,:3],p[...,3:]); return p
def big(a,x0,y0,x1,y1):
    c=(a[y0:y1,x0:x1]>.5).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(c); i=1+np.argmax(s[1:,4]); k=cv2.dilate((l==i).astype(np.uint8),np.ones((3,3)))
    o=np.zeros_like(a); o[y0:y1,x0:x1]=a[y0:y1,x0:x1]*k; return o
L={}
s=big(al,70,405,245,1190); s=fill(s,900); L['stick']=rgba(s,70,405,245,1190,3)
s=big(al,895,1080,1035,1240); s=fill(s,4000); L['remote']=rgba(s,895,1080,1035,1240,3)
t=al.copy(); t[:,:205]=0; t[:1225,:600]=0; t[:1225,760:]=0; t[1000:1240,880:]=0; t[1505:,520:1085]=0; t[1566:]=0; t[:425]=0
t=fill(t,500); _q=np.zeros(t.shape,np.uint8); cv2.fillPoly(_q,[np.int32([(648,1252),(668,1256),(655,1290),(608,1348),(505,1538),(455,1545),(562,1350),(574,1318),(604,1303)])],1); t=np.maximum(t,_q.astype(t.dtype)); t=big(t,205,425,1150,1566)
O=(200,200,1160,1570)     # מקור הצירים של כל שכבות החצובה
def poly(p): q=np.zeros(al.shape,np.uint8); cv2.fillPoly(q,[np.int32(p)],1,cv2.LINE_AA); return q
Lg=poly([(626,1238),(628,1272),(560,1312),(240,1520),(205,1520),(205,1480),(600,1238)])
Fg=poly([(630,1262),(645,1246),(668,1250),(676,1262),(640,1345),(510,1566),(440,1566),(440,1535),(560,1345),(566,1315),(600,1296)])
Rg=poly([(696,1240),(716,1240),(1150,1520),(1150,1545),(1100,1545),(860,1385),(720,1285),(697,1262)])
Bg=poly([(692,1262),(722,1282),(780,1362),(865,1480),(850,1496),(815,1496),(735,1370),(692,1312)])
full=t.copy()
L['full']=rgba(full,*O)
for n,q in(('legL',Lg),('legF',Fg),('legR',Rg),('legB',Bg)): L[n]=rgba(fill(t*q,900),*O)
col=poly([(626,1226),(706,1226),(706,1262),(693,1262),(693,1455),(700,1500),(636,1500),(638,1440),(642,1262),(626,1262)]); L['hub']=rgba(np.maximum(t*col,poly([(645,1262),(690,1262),(690,1448),(645,1448)])),*O)
segs=[535,590,645,692,735,787,848,933,1235]
for i in range(8): z=t.copy(); z[:segs[i]]=0; z[segs[i+1]:]=0; z[:, :630]=0; z[:,702:]=0; L[f'seg{i}']=rgba(z,*O)
h=t.copy(); h[536:]=0
hd=im.copy(); 
for y in range(330,428): hd[y,668:702]=im[432+(y%40),668:702]; h[y,668:702]=t[450,668:702]
ring=cv2.warpAffine(im,np.float32([[.8,0,684-157*.8],[0,.8,276-711*.8]]),(1600,1600),flags=cv2.INTER_AREA)
Y,X=np.mgrid[0:1600,0:1600]; R=np.hypot(X-684,Y-276); ra=np.clip(58.2-R,0,1)*np.clip(R-44.3,0,1)
im=np.where(ra[...,None]>0,ring,hd); h=np.maximum(h,ra); L['head']=rgba(h,*O)
im=cv2.imread(D+'1005011609923941/img_04.jpg').astype(np.float32)
# טלפון, פי 5, עם דף החנות על המסך
u=5; x0,y0,x1,y1=600,104,760,432; c=cv2.resize(im[y0:y1,x0:x1],None,fx=u,fy=u,interpolation=cv2.INTER_CUBIC)
def rr(p,r): # מלבן מעוגל בתוך מרובע
    q=np.zeros((1640,800),np.uint8); cv2.rectangle(q,(r,0),(800-r,1640),255,-1); cv2.rectangle(q,(0,r),(800,1640-r),255,-1)
    for a_,b_ in((r,r),(800-r,r),(r,1640-r),(800-r,1640-r)): cv2.circle(q,(a_,b_),r,255,-1)
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[800,0],[800,1640],[0,1640]]),np.float32([((a-x0)*u,(b-y0)*u) for a,b in p])); return cv2.warpPerspective(q,M,(800,1640),flags=cv2.INTER_AREA)/255.,M
body,_=rr([(610,117.5),(749,114),(749,419.5),(609.5,423.5)],114)
scr,M=rr([(612,118.5),(742,115.5),(741.5,419),(610,420.5)],98)
pg=cv2.imread('phone.png'); Yt=15761
A=pg[Yt-560:Yt-560+2120].copy(); hh=pg[:340]; A[:340]=hh; S=cv2.resize(A,(800,1571),interpolation=cv2.INTER_AREA); S=np.vstack([np.full((69,800,3),S[2,2],np.uint8),S])
w=cv2.warpPerspective(S,M,(800,1640),flags=cv2.INTER_AREA).astype(np.float32); c=c*(1-scr[...,None])+w*scr[...,None]
cv2.ellipse(c,(int((677-x0)*u),int((130.5-y0)*u)),(0,0),0,0,360,(0,0,0),-1)
cv2.rectangle(c,(int((662-x0)*u),int((125-y0)*u)),(int((692-x0)*u),int((136-y0)*u)),(12,12,12),-1)
for xx in(662,692): cv2.circle(c,(int((xx-x0)*u),int((130.5-y0)*u)),27,(12,12,12),-1,cv2.LINE_AA)
L['phone']=np.dstack([np.clip(c,0,255)*body[...,None],body*255]).astype(np.float32)
# תאורה
l=cv2.imread(D+'1005010639102921/img_01.jpg').astype(np.float32); c=l[105:540,130:375]
g=(c.min(2)<236).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(g); g=(lb==1+np.argmax(st[1:,4])).astype(np.uint8)
cs,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); g[:]=0; cv2.drawContours(g,cs,-1,1,-1)
c=cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); g=cv2.resize(cv2.erode(g,np.ones((3,3))).astype(np.float32),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(g,(0,0),2.2); g=np.clip((g-.35)/.4,0,1)
b=cv2.GaussianBlur(c,(0,0),3); c=np.clip(c+.6*(c-b),0,255); L['light']=np.dstack([c*g[...,None],g*255]).astype(np.float32)
np.savez('L.npz',**{k:np.clip(v,0,255).astype(np.uint8) for k,v in L.items()})
for k,v in L.items(): print(k,v.shape)
G=np.array([90,170,90],np.float32)
def show(ps): 
    o=np.full(ps[0].shape[:2]+(3,),G,np.float32)
    for p in ps: o=o*(1-p[...,3:]/255)+p[...,:3]
    return o
H=1320
def fit(x): return cv2.resize(x,(int(x.shape[1]*H/x.shape[0]),H),interpolation=cv2.INTER_AREA)
row=[fit(show([L[f'seg{i}'] for i in range(8)]+[L['full'],L['head']])),fit(show([L['legB'],L['legL'],L['legR'],L['hub'],L['legF']])),fit(show([L['phone']])),fit(show([L['light']])),fit(show([L['stick']])),fit(show([L['remote']]))]
cv2.imwrite('s.jpg',np.hstack(row))
