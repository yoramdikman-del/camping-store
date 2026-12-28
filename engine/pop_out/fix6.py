import cv2,numpy as np,os
src=open('cut6.py').read().split("Image.open('src/bag/6")[0]; exec(src)
def big(a):
    N,l,s,_=cv2.connectedComponentsWithStats((a[...,3]>60).astype('u1')); a[...,3]*=cv2.dilate((l==1+np.argmax(s[1:,4])).astype('u1'),np.ones((5,5))); return a
def poly(a,P,x0,force):
    k=800/620; m=np.zeros((3200,3200),'u1'); cv2.fillPoly(m,[np.int32([((x-x0)*k*4,y*k*4) for x,y in P])],255); m=cv2.GaussianBlur(cv2.resize(m,(800,800),interpolation=cv2.INTER_AREA),(0,0),1); a[...,3]=m if force else np.minimum(m,np.clip(a[...,3].astype(int)*3,0,255).astype('u1')); return a
a=cv2.imread('b2/bagmain.png',-1); a=poly(a,[(671,452),(680,400),(700,360),(740,322),(900,226),(953,203),(955,186),(985,178),(1040,180),(1085,196),(1110,228),(1138,280),(1149,330),(1146,345),(1130,382),(1100,398),(755,520),(672,490)],630,True); cv2.imwrite('b2/bagmain.png',a)
a=cv2.imread('b2/bagopen.png',-1); a=big(poly(a,[(1290,370),(1300,352),(1360,350),(1375,360),(1370,320),(1450,240),(1536,205),(1545,195),(1565,198),(1575,235),(1625,245),(1680,50),(1700,36),(1752,70),(1718,245),(1790,248),(1830,280),(1850,340),(1850,380),(1820,440),(1800,475),(1480,590),(1350,607),(1325,590),(1280,562),(1270,555),(1285,520),(1325,480),(1290,455)],1260,False)); cv2.imwrite('b2/bagopen.png',a)
S4=I('selfie/4.jpg'); go(S4[90:1590,190:1160],'tripod'); a=cv2.imread('b2/tripod.png',-1); d=a[...,3].copy(); L0,L1=816-190,836-190; keep=np.zeros(1500,bool); k=1500/600; 
for y0,y1 in((1216,1264),(1290,1322),(1350,1404)): keep[y0:y1]=1
d[~keep,L0-2:L1+2]=0; d[:20,600:680]=0; a[...,3]=d; cv2.imwrite('b2/tripod.png',big(a))
print(cv2.imread('b2/tripod.png',-1).shape)
def mk(D,im,cuts):
    os.makedirs(D,exist_ok=True); h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8)
    for al,x,y in cuts: m[y:y+al.shape[0],x:x+al.shape[1]]|=((al>8)*255).astype('u1')
    m=cv2.dilate(m,np.ones((21,21))); s=cv2.resize(im,(250,250),interpolation=cv2.INTER_AREA); e=cv2.resize(cv2.GaussianBlur(cv2.inpaint(s,cv2.resize(m,(250,250)),5,cv2.INPAINT_TELEA),(0,0),4),(w,h)); M=cv2.GaussianBlur(m,(0,0),4)[...,None]/255.
    cv2.imwrite(D+'/p_full.jpg',im,[1,96]); cv2.imwrite(D+'/p_empty.jpg',(im*(1-M)+e*M).astype('u1'),[1,96])
mk('bag',I('bag/main.jpg'),[(cv2.imread('b2/bagmain.png',-1)[...,3],0,0)])
S1=I('selfie/1.jpg'); b=S1.copy(); q=np.zeros((800,800),'u1'); q[125:548,102:396]=255; q[540:618,76:396]=255; e=b.copy(); e[q>0]=255; e[126:618,372:400]=b[126:618,372:400]*0+255; cv2.imwrite('selfie_full.png',b); os.makedirs('selfie',exist_ok=True); cv2.imwrite('selfie/p_full.jpg',b,[1,96]); cv2.imwrite('selfie/p_empty.jpg',e,[1,96])
o=[]
for n in 'bagmain bagopen tripod'.split():
    a=cv2.imread(f'b2/{n}.png',-1); k=620/max(a.shape[:2]); a=cv2.resize(a,None,fx=k,fy=k); A=a[...,3:]/255; c=np.full((620,620,3),(90,130,40),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; o.append(c)
o.append(cv2.resize(cv2.imread('selfie/p_empty.jpg'),(620,620))); cv2.imwrite('sheet.jpg',np.hstack(o))
