src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
S='src/'
def go(im,name,fix=0):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite(name,np.dstack([im,(m*255).astype('u1')]))
os.makedirs('b1',exist_ok=True)
i=cv2.imread(S+'1005005481362081/main.png'); go(i[410:800,20:500],'b1/sensorA.png'); go(i[410:800,505:985],'b1/sensorB.png')
i=cv2.imread(S+'1005005481362081/img_02.jpg'); go(i[0:420,30:530],'b1/sensor3d.png')
i=cv2.imread(S+'1005005481362081/img_05.jpg'); go(i[480:1400,960:1600],'b1/gps.png')
i=cv2.imread(S+'1005008263492037/main.jpg'); go(i[110:760,20:780],'b1/bell.png')
i=cv2.imread(S+'1005007628477562/main.jpg'); go(i[70:790,:],'b1/light.png')
i=cv2.imread(S+'1005007628477562/img_06.jpg'); go(i[300:800],'b1/light2.png')
i=cv2.imread(S+'1005008408189699/img_05.jpg'); go(i[130:1024,0:1024],'b1/strap.png'); 
i=cv2.imread(S+'1005008408189699/img_03.jpg'); go(i[130:590],'b1/conn.png')
i=cv2.imread(S+'vest/2.jpg'); go(i[500:1170,140:920],'b1/vest2.png')
i=cv2.imread(S+'vest/3.jpg'); go(i[470:1230,330:760],'b1/vest3.png'); 
i=cv2.imread(S+'vest/1.jpg'); go(i[540:1130,110:920],'b1/vestin.png')
o=[]
for f in sorted(glob.glob('b1/*.png')):
    a=cv2.imread(f,-1); print(f,a.shape); s=360/max(a.shape[:2]); a=cv2.resize(a,None,fx=s,fy=s); A=a[...,3:]/255; c=np.full((370,370,3),(60,160,60),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,f[3:],(4,364),0,.6,(255,255,255),2); o.append(c)
while len(o)%6:o.append(np.zeros((370,370,3),np.uint8))
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[k:k+6]) for k in range(0,len(o),6)]))
