src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
I=lambda p: cv2.imread('src/'+p)
def go(im,name):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite('b2/'+name+'.png',np.dstack([im,(m*255).astype('u1')]))
S=lambda im,k,x0,y0,x1,y1: im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]
M1=I('mic/img_01.jpg'); k=1500/330; go(S(M1,k,28,45,285,315),'micmain')
for nn,b in dict(m1=(30,50,95,158),m2=(208,53,282,162),c1=(125,43,185,122),c2=(118,142,182,215)).items(): go(S(M1,k,*b),'mic_'+nn)
R1=I('rem/img_01.jpg'); k=1000/330; go(S(R1,k,115,25,215,290),'remote2'); R2=I('rem/img_02.jpg'); go(S(R2,k,150,5,325,140),'sony')
C1=I('clip/img_01.jpg'); k=800/330; go(S(C1,k,30,40,300,262),'clipmain'); C6=I('clip/img_06.jpg'); go(S(C6,k,30,45,300,325),'clipexp'); C2=I('clip/img_05.jpg'); go(S(C2,k,85,70,300,260),'cliph')
o=[]
for nn in 'micmain mic_m1 mic_m2 mic_c1 mic_c2 remote2 sony clipmain clipexp cliph'.split():
    a=cv2.imread(f'b2/{nn}.png',-1); k=380/max(a.shape[:2]); h0=a.shape[:2]; a=cv2.resize(a,None,fx=k,fy=k); A=a[...,3:]/255; c=np.full((400,390,3),(60,160,60),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,nn+str(h0),(4,396),0,.5,(255,255,255),1); o.append(c)
cv2.imwrite('sheet2.jpg',np.vstack([np.hstack(o[:5]),np.hstack(o[5:])]))
