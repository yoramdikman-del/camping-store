import cv2,numpy as np
src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
def key(a,lo=205,hi=246): m=a.min(2).astype(np.float32); return np.clip((hi-m)/(hi-lo),0,1)
def save(p,a,al):
    A=np.maximum(al,.02)[...,None]; c=np.clip((a-255*(1-A))/A,0,255); c=np.where(al[...,None]<.97,c,a); cv2.imwrite(p,np.dstack([c,al*255]).astype(np.uint8))
f=cv2.imread('li/fold.png'); al=key(f); al[232:312,318:408]=1
m=np.ones(al.shape,np.uint8)
cv2.fillPoly(m,[np.int32([(498,120),(551,165),(577,195),(594,228),(600,258),(588,285),(576,305),(802,330),(802,100)]),np.int32([(496,192),(520,200),(545,212),(560,235),(561,262),(538,295),(488,238)])],0)
al*=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)
z=f[115:305,485:605].astype(np.float32); l=z.mean(2,keepdims=True); g=np.clip(l*.8*np.array([.72,.98,1.22]),0,255); sk=((z[...,2]-z[...,0]>45)&(z[...,2]>120))[...,None]; f[115:305,485:605]=np.where(sk,g,z).astype(np.uint8)
save('li/fold_c.png',f[:,::-1],al[:,::-1])
o_=cv2.imread('li/open.png'); al=key(o_); h,w=al.shape
y0,y1,x0,x1=[int(v) for v in(.13*h,.24*h,.27*w,.47*w)]; al[y0:y1,x0:x1]=1; al[:,int(.985*w):]=0; save('li/open_c.png',o_,al)
D='/home/claude/yoramdikman-del/camp-main/media/'
b=cv2.imread(D+'1005007267332446/img_01.jpg')[140:650,240:540]; mb=matte(b); hole=np.zeros(mb.shape,bool); hole[0:88,95:205]=True; mb[hole&(b.min(2)>205)]=0; cv2.imwrite('li/bag_c.png',np.dstack([b,(mb*255).astype('u1')]))
v=cv2.imread(D+'1005005191724799/img_01.jpg')[70:740,0:800]; v[:75,:150]=255; ms=np.maximum(matte(v),key(v,215,240)); k=cv2.connectedComponentsWithStats((ms>.3).astype('u1')); big=1+np.argmax(k[2][1:,4]); ms=ms*(k[1]==big); save('li/stove_c.png',v,ms)
R=[]
for p in('fold_c','open_c','bag_c','stove_c'):
    q=cv2.imread(f'li/{p}.png',-1).astype(np.float32); z=560/q.shape[0]; q=cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_AREA); A=q[...,3:]/255; R.append(q[...,:3]*A+np.array([130,90,60])*(1-A))
cv2.imwrite('s.jpg',np.hstack(R))
