src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
os.makedirs('b2',exist_ok=True); I=lambda p: cv2.imread('src/'+p)
def go(im,name):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite('b2/'+name+'.png',np.dstack([im,(m*255).astype('u1')]))
r=I('rat/5.jpg'); go(r[200:1370,760:1400],'ratclosed'); r=I('rat/1.jpg'); go(r[530:1490,20:1400],'ratopen')
for k,(a,b) in enumerate([(655,702),(752,805),(845,890),(915,960),(990,1034),(1060,1106),(1126,1172),(1198,1246),(1268,1312),(1338,1392)]): go(r[482:618,a:b],f'bit{k}')
r=I('rat/3.jpg'); go(r[470:1025,660:850],'wrench')
P=I('1005007099789216/main.jpg'); go(P[500:1230,40:1180],'pump'); P=I('1005007099789216/img_06.jpg'); go(P[420:1070,470:745],'pumpv')
C=I('1005006941079004/main.jpg'); go(C[80:760,10:385],'cagered')
for nn,b in dict(blue=(110,410,395,580),black=(110,410,590,775),purple=(430,750,395,580),yellow=(430,750,590,775)).items(): go(C[b[0]:b[1],b[2]:b[3]],'cage'+nn)
C=I('1005006941079004/img_02.jpg'); go(C[80:800,60:660],'cagebottle')
S=I('1005005150340760/main.jpg'); go(S[20:780,70:700],'saddle'); S=I('1005005150340760/img_04.jpg'); go(S[330:750,90:760],'saddlef')
G=I('1005010708281380/main.jpg'); go(G[380:1020,20:1120],'gripopen'); G=I('1005010708281380/img_06.jpg'); go(G[1100:1360,270:740],'gripfold'); G=I('1005010708281380/img_05.jpg'); go(G[450:1590,180:1400],'grip120'); 
o=[]
for f in sorted(glob.glob('b2/*.png')):
    a=cv2.imread(f,-1); s=290/max(a.shape[:2]); h0=a.shape[:2]; a=cv2.resize(a,None,fx=s,fy=s); A=a[...,3:]/255; c=np.full((310,300,3),(60,160,60),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,f[3:-4]+str(h0),(4,304),0,.45,(255,255,255),1); o.append(c)
while len(o)%8:o.append(np.zeros((310,300,3),np.uint8))
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[k:k+8]) for k in range(0,len(o),8)]))
