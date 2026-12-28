import cv2,numpy as np
k=cv2.imread('k0.jpg'); S=4
inn=np.float32([[122,430],[774,500],[420,127],[500,848],[277,785],[235,745],[200,215],[640,215],[700,735],[140,330],[760,410],[745,650],[150,590],[320,150],[600,825]])-60
out=np.float32([[82,430],[815,500],[400,90],[500,886],[240,800],[370,868],[163,195],[692,195],[745,745],[90,330],[800,400],[795,620],[110,600]])-60
g=cv2.GaussianBlur(k,(0,0),1.2).astype(np.float32); gm=np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)).max(2); gm=np.minimum(gm,120)
ei=cv2.fitEllipse(inn); eo=cv2.fitEllipse(out); print(ei,eo)
d=k.copy(); cv2.ellipse(d,ei,(0,255,0),1); cv2.ellipse(d,eo,(0,0,255),1)
H,W=k.shape[:2]; P=60
def m(e,off):
    (cx,cy),(w,h),t=e; th=np.linspace(0,2*np.pi,1440,endpoint=False); T=np.radians(t); x=w/2*np.cos(th); y=h/2*np.sin(th); X=x*np.cos(T)-y*np.sin(T); Y=x*np.sin(T)+y*np.cos(T)
    an=np.degrees(np.arctan2(Y,X)); ks=sorted(off); K=np.array([q-360 for q in ks]+ks+[q+360 for q in ks],float); V=np.array([off[q] for q in ks]*3,float); d=np.interp(an,K,V); r=np.hypot(X,Y); X*=1+d/r; Y*=1+d/r
    a=np.zeros((H*S+2*P*S,W*S+2*P*S),np.uint8); cv2.fillPoly(a,[np.round(np.stack([(X+cx+P)*S,(Y+cy+P)*S],1)).astype(np.int32)],255); return cv2.resize(cv2.GaussianBlur(a,(0,0),S*.6),None,fx=1/S,fy=1/S,interpolation=cv2.INTER_AREA)
OO={-90:-8,-112:-9,-135:-5,-70:-12,-58:-17,-45:-19,-30:-15,-12:-6,0:-3,45:-2,80:-2,100:-6,120:-9,140:-8,155:-4,180:-2}; II={-150:7,-135:10,-120:9,-100:3,-80:1,-45:2,0:2,60:2,100:2,125:3,140:8,152:14,165:13,180:9,-165:7}
o=m(eo,OO); i=m(ei,II); kp=cv2.copyMakeBorder(k,P,P,P,P,cv2.BORDER_REPLICATE)
A=np.clip(o.astype(int)-i,0,255).astype(np.uint8); cv2.imwrite('ring.png',np.dstack([kp,A])); cv2.imwrite('glass.png',i)
t=np.full_like(kp,(200,170,90)); a=A[...,None]/255; t=(kp*a+t*(1-a)).astype(np.uint8)
cv2.imwrite('rc.jpg',np.hstack([cv2.copyMakeBorder(d,P,P,P,P,cv2.BORDER_CONSTANT),t]))
