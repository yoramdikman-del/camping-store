import sys; sys.path.insert(0,'/home/claude/brand/camping')
import numpy as np,cv2
from PIL import Image
from rembg import new_session,remove
s=new_session('isnet-general-use')
PX=900; SW=1800
def op(f): return np.array(Image.open(f).convert('RGB'))
def paint(a,wipes):
    m=np.zeros(a.shape[:2],np.uint8)
    for x0,y0,x1,y1 in wipes: m[max(0,y0):y1,max(0,x0):x1]=255
    return cv2.inpaint(a,m,9,cv2.INPAINT_TELEA) if len(wipes) else a
def lay(img,cutA,blobs):
    a=cutA/255.; h,w=a.shape; yy,xx=np.mgrid[:h,:w]; f=np.zeros((h,w))
    for cx,cy,rx,ry in blobs: d=np.hypot((xx-cx)/rx,(yy-cy)/ry); f=np.maximum(f,np.clip((1-d)/.45,0,1))
    f=f*f*(3-2*f); return np.dstack([img,np.maximum(f,a)*255]).astype(np.float32)
def warp(l,M,size): 
    p=l.copy(); p[...,:3]*=p[...,3:]/255; return cv2.warpAffine(p,M,size,flags=cv2.INTER_CUBIC)
def M(src0,src1,dst0,dst1):
    a=np.array(src1,float)-src0; b=np.array(dst1,float)-dst0; k=complex(*b)/complex(*a); r=np.array([[k.real,-k.imag],[k.imag,k.real]]); t=np.array(dst0)-r@np.array(src0); return np.hstack([r,t[:,None]])
# ידית
g=paint(op('grip.jpg')[285:1000,0:470],[(176,122,470,136),(355,300,470,315),(330,476,470,488),(161,121,178,137),(340,300,355,316),(318,474,334,490)]); ga=np.array(Image.open('g.png'))[...,3]
for x0,y0,x1,y1 in((436,110,470,145),(395,295,470,320),(358,470,470,492)): ga[y0:y1,x0:x1]=0
A=lay(g,ga,[(20,170,135,190)])
# נעילה
l=op('lock.png')[330:1060,22:778]; la=np.array(Image.open('l.png'))[...,3]; yy,xx=np.mgrid[:730,:756]; hole=np.hypot(xx-589,yy-638)<150
B=lay(l,la,[(150,130,330,230)])
# חוד
t=paint(op('tip.png')[390:1080,24:520],[(368,145,496,235),(372,200,496,222),(440,470,496,600),(430,245,496,315)]); ta=np.array(Image.open('t.png'))[...,3]; T=lay(t,ta,[])
yA=260; endA=yA+715*2.08; lockY=endA+900; H_=9000
strip=np.zeros((H_,SW,4),np.float32)
MA=M((321,650),(321,700),(PX,yA+650*2.08),(PX,yA+700*2.08))
# ציר בנעילה: (5,678)->(220,536), הקצה התחתון הוא השמאלי
k=1.82; v=np.array([-215,142.]);L=np.hypot(*v); p0=np.array([220,536.]); MB=M(p0,p0+v,(PX,lockY),(PX,lockY+L*k))
endB=lockY+L*k
tipY=endB+2300; k3=1.05; MT=M((113,10),(159,120),(PX,tipY),(PX,tipY+np.hypot(46,110)*k3*1.0))
def over(dst,src): a=src[...,3:]/255; dst*=(1-a); dst+=src
# קנה: חתך רוחב אמיתי מהידית ומהחוד
def tube(y0,y1,col):
    n=int(y1-y0); w=104; c=cv2.resize(col.astype(np.float32)[None],(w,1),interpolation=cv2.INTER_CUBIC)[0]; seg=np.zeros((n,SW,4),np.float32); al=np.clip(np.minimum(np.arange(w)+.5,w-np.arange(w)-.5)/2.2,0,1)*255; seg[:,PX-w//2:PX+w//2,:3]=c*al[:,None]/255; seg[:,PX-w//2:PX+w//2,3]=al; strip[int(y0):int(y0)+n]=strip[int(y0):int(y0)+n]*(1-seg[...,3:]/255)+seg
cA=g[645:705,298:345].mean(0); 
wt=warp(T,MT,(SW,H_)); y=int(tipY+20); cT=wt[y:y+40,PX-50:PX+50,:3].mean(0)
tube(endA-60,lockY+30,cA); tube(endB-40,tipY+40,cT)
for ly in(endB+700,endB+1500):   # חיבורי המקטעים
    ly=int(ly); w=62; c=np.linspace(-1,1,2*w); sh=(28+70*np.exp(-((c+.35)/.22)**2))[None,:,None]*np.ones((90,1,3)); strip[ly:ly+90,PX-w:PX+w,:3]=sh; strip[ly:ly+90,PX-w:PX+w,3]=255
over(strip,wt); wb=warp(B,MB,(SW,H_)); over(strip,wb); over(strip,warp(A,MA,(SW,H_)))
# רקע בוקה מהצילום של הספק
b=cv2.GaussianBlur(op('light.jpg')[255:930,434:968],(0,0),16); 
tiles=[cv2.resize(x,(1500,1500)) for x in (b[::-1],b,b[::-1],b,b[::-1])]; bg=cv2.GaussianBlur(np.vstack(tiles).astype(np.float32),(0,0),60); n=len(bg)
rng=np.random.default_rng(5); g0=bg.mean((0,1)); bg=g0+(bg-g0)*.75; k_=np.linspace(1.05,.72,n)[:,None,None]; bg=bg*k_*np.array([.98,1.,.86])
for _ in range(150):
    x,y0,r_=rng.integers(0,1500),rng.integers(0,n),int(rng.uniform(25,95)); m=np.zeros((n,1500),np.float32) if 0 else None
    a0,a1,b0,b1=max(0,y0-r_-20),min(n,y0+r_+20),max(0,x-r_-20),min(1500,x+r_+20); yy,xx=np.mgrid[a0:a1,b0:b1]; d=np.hypot(yy-y0,xx-x); w_=np.clip((r_-d)/7+.5,0,1)*(.75+.25*(d/r_)); bg[a0:a1,b0:b1]+=w_[...,None]*np.array([90,88,48])*rng.uniform(.12,.5)
bg=np.clip(bg,0,255)
np.savez('strip.npz',strip=np.clip(strip,0,255).astype(np.uint8),bg=bg.astype(np.uint8),meta=np.array([yA,endA,lockY,endB,tipY]))
print(endA,lockY,endB,tipY)
# סצנת המקל המקופל
f=op('light.jpg')[253:930,434:969]; r=np.array(remove(Image.fromarray(f[:640]),session=s)); kk,ll,ss,_=cv2.connectedComponentsWithStats((r[...,3]>110).astype(np.uint8)); r[...,3]=r[...,3]*(ll==1+np.argmax(ss[1:,4])); Image.fromarray(r).save('fold.png')
big=op('size.jpg')[640:785,125:960]; w=np.clip((246-big.min(2).astype(float))/40,0,1)*255; kk,ll,ss,_=cv2.connectedComponentsWithStats((w>60).astype(np.uint8)); mm=cv2.dilate((ll==1+np.argmax(ss[1:,4])).astype(np.uint8),np.ones((3,3))); w=w*mm; Image.fromarray(np.dstack([big,w]).astype(np.uint8)).save('pole.png')
S=np.clip(strip[...,:3]+cv2.resize(bg,(SW,H_))*(1-strip[...,3:]/255),0,255).astype(np.uint8)
q=np.hstack([S[int(a):int(a)+1800,200:1600] for a in(0,2150,tipY-700)]); im=Image.fromarray(q).resize((1500,643)); c=Image.new('RGB',(1500,1100),(150,90,90)); c.paste(im,(0,0)); z=Image.open('fold.png'); z.thumbnail((400,440)); c.paste(z,(0,650),z); z=Image.open('pole.png'); c.paste(z,(420,700),z); c.save('q.jpg',quality=90)
