src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
I=lambda p: cv2.imread('src/'+p)
def go(im,name):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite('b2/'+name+'.png',np.dstack([im,(m*255).astype('u1')]))
print(I('mag/main.jpg').shape,I('mag/4.jpg').shape)
go(I('mag/main.jpg'),'magmain'); go(I('mag/4.jpg')[520:1390,30:770],'magphone'); go(I('mag/2.jpg')[1240:1480,300:680],'magfold'); go(I('mag/2.jpg')[290:500,50:870],'maglong')
def big(n,k=1,poly=None,cut=None,thr=60):
    a=cv2.imread(f'b2/{n}.png',-1)
    if cut:
        for x0,y0,x1,y1 in cut: a[y0:y1,x0:x1,3]=0
    if poly: m=np.zeros(a.shape[:2],'u1'); cv2.fillPoly(m,[np.int32(poly)],255); a[...,3]=np.minimum(a[...,3],m)
    N,l,s,_=cv2.connectedComponentsWithStats((a[...,3]>thr).astype('u1')); ids=1+np.argsort(-s[1:,4])[:k]; m=cv2.dilate(np.isin(l,ids).astype('u1'),np.ones((5,5))); a[...,3]*=m; cv2.imwrite(f'b2/{n}.png',a)
big('cagered',cut=[(0,0,375,28)]); big('ratclosed',cut=[(0,0,110,280)]); big('ratopen',cut=[(860,200,1380,560)]); big('gripfold',cut=[(0,190,470,260)]); big('cagebottle',thr=150)
k=1140/290; big('pump',poly=[(int((x-905)*k),int((y-620)*k)) for x,y in [(905,755),(925,735),(1085,640),(1108,636),(1125,652),(1122,668),(1105,685),(950,790),(925,795),(908,780)]])
for f in glob.glob('b2/bit*.png'): 
    a=cv2.imread(f,-1); a[130:,:,3]=0; cv2.imwrite(f,a)
o=[]
for n in 'cagered ratclosed ratopen gripfold cagebottle pump magmain magphone magfold maglong'.split():
    a=cv2.imread(f'b2/{n}.png',-1); s=380/max(a.shape[:2]); h0=a.shape[:2]; a=cv2.resize(a,None,fx=s,fy=s); A=a[...,3:]/255; c=np.full((400,390,3),(60,160,60),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,n+str(h0),(4,394),0,.5,(255,255,255),1); o.append(c)
m=cv2.resize(I('mag/main.jpg'),(390,400)); o+= [m,m*0]
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[k:k+6]) for k in range(0,12,6)]))
