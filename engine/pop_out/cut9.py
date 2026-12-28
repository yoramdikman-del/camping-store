src=open('cut8.py').read().split("M1=I(")[0]; exec(src)
_n=n
_go=go
def go(im,name):
    global n
    o_=n; n=_n; _go(im,name); n=o_
def fill(nn,er=5,thr=90):
    a=cv2.imread(f'b2/{nn}.png',-1); m=cv2.morphologyEx((a[...,3]>thr).astype('u1'),cv2.MORPH_CLOSE,np.ones((15,15))); c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(m); cv2.drawContours(f,[max(c,key=cv2.contourArea)],-1,1,-1); g=cv2.erode(f,np.ones((er,er))); a[...,3]=np.where(g>0,255,np.where(f>0,a[...,3],0)); cv2.imwrite(f'b2/{nn}.png',a)
M1=I('mic/img_01.jpg'); k=1500/330; go(S(M1,k,112,36,195,132),'mic_c1'); fill('mic_c1'); fill('mic_m2'); fill('micmain')
a=cv2.imread('b2/remote2.png',-1); fill('remote2'); a=cv2.imread('b2/remote2.png',-1); h=cv2.dilate(((a[...,:3].min(2)>225)&(np.arange(a.shape[0])[:,None]>560)).astype('u1'),np.ones((3,3))); a[...,3][h>0]=0; cv2.imwrite('b2/remote2.png',a)
fill('sony',3); a=cv2.imread('b2/sony.png',-1); fill('clipmain',3)
L1=I('lens/img_01.jpg'); go(L1[120:990],'lensmain'); L2=I('lens/img_02.jpg'); f=1000/900
go(L2[int(255*f):int(815*f),int(365*f):int(890*f)],'lenscase'); fill('lenscase',3)
xs=[(45,185),(200,338)]; ys=[(84,200),(228,355),(380,500),(525,640),(668,800)]
for i in range(10): x=xs[i%2]; y=ys[i//2]; go(L2[int(y[0]*f):int(y[1]*f),int(x[0]*f):int(x[1]*f)],f'ln{i}'); fill(f'ln{i}',3)
L4=I('lens/img_04.jpg'); L5=I('lens/img_05.jpg')
def pr(im,r,n):
    y0,y1=r; b=im[int(y0*f)+2:int(y1*f)-2]
    for t,(x0,x1) in dict(b=(308,591),a=(597,881)).items(): z=b[:,int(x0*f)+2:int(x1*f)-2]; z=cv2.resize(z,(860,480),interpolation=cv2.INTER_LANCZOS4); g=cv2.GaussianBlur(z,(0,0),3); cv2.imwrite(f'b2/pp_{n}{t}.png',cv2.addWeighted(z,1.5,g,-.5,0))
pr(L4,(76,234),'w'); pr(L4,(405,562),'f'); pr(L4,(240,398),'m'); pr(L5,(570,728),'k')
for n,(im,b) in dict(w=(L4,(25,88,175,226)),f=(L4,(28,414,176,548)),m=(L4,(28,268,172,380)),k=(L5,(14,582,162,710))).items(): go(im[int(b[1]*f):int(b[3]*f),int(b[0]*f):int(b[2]*f)],'li_'+n); fill('li_'+n,3)
C2=I('clip/img_02.jpg'); C3=I('clip/img_03.jpg'); cv2.imwrite('sheet3.jpg',np.hstack([C2,C3]))
def mk(D,im,nn,x,y,logo=0):
    import os; os.makedirs(D,exist_ok=True); al=cv2.imread(f'b2/{nn}.png',-1)[...,3]; h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8); m[y:y+al.shape[0],x:x+al.shape[1]]=(al>8)*255; m=cv2.dilate(m,np.ones((23,23))); e=im.copy(); e[m>0]=255; cv2.imwrite(D+'/p_full.jpg',im,[1,96]); cv2.imwrite(D+'/p_empty.jpg',e,[1,96])
mk('mic',M1,'micmain',int(28*1500/330),int(45*1500/330)); mk('rem',I('rem/img_01.jpg'),'remote2',int(115*1000/330),int(25*1000/330)); mk('lens',L1,'lensmain',0,120); mk('clip',I('clip/img_01.jpg'),'clipmain',int(30*800/330),int(40*800/330))
o=[]
for nn in ['micmain','mic_c1','mic_m2','remote2','sony','clipmain','lensmain','lenscase','li_f','li_m','li_k','li_w']+[f'ln{i}' for i in range(10)]:
    a=cv2.imread(f'b2/{nn}.png',-1); k=230/max(a.shape[:2]); h0=a.shape[:2]; a=cv2.resize(a,None,fx=k,fy=k); A=a[...,3:]/255; c=np.full((250,235,3),(120,80,40),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,nn+str(h0),(4,246),0,.35,(255,255,255),1); o.append(c)
o+= [cv2.resize(cv2.imread(f'b2/pp_{n}a.png'),(235,250)) for n in 'wf']
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[i:i+8]) for i in(0,8,16)]))
