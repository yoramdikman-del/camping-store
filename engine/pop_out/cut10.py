import onnxruntime as o_,cv2,numpy as np
from PIL import Image as _I
SES=o_.InferenceSession('isnet.onnx'); INN=SES.get_inputs()[0].name
def matte(im):
    x=cv2.cvtColor(cv2.resize(im,(1024,1024)),cv2.COLOR_BGR2RGB).astype('f4')/255-.5; y=SES.run(None,{INN:x.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(y.max()-y.min()); return cv2.resize(y,(im.shape[1],im.shape[0])).clip(0,1)
for nm,p,b in(('gps2',2,(.2,.1,.8,.97)),('glov',4,(0,0,1,1)),('glas',5,(0,.2,1,.72))):
    a=cv2.cvtColor(np.array(_I.open(f'src/cards/{p}.jpg').convert('RGB')),cv2.COLOR_RGB2BGR); h,w=a.shape[:2]; im=a[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)].copy()
    if nm=='glov': im[:int(.18*h),:int(.33*w)]=im[5,400]
    q=60 if nm!='glas' else 0; z=cv2.copyMakeBorder(im,q,q,q,q,cv2.BORDER_REPLICATE); al=(matte(z)[q:z.shape[0]-q,q:z.shape[1]-q]*255).astype('u1'); m=(al>110).astype('u1'); N,l,st,_=cv2.connectedComponentsWithStats(m); keep=np.isin(l,[i for i in range(1,N) if st[i,4]>.08*st[1:,4].max()]).astype('u1'); al=al*cv2.dilate(keep,np.ones((3,3)))
    if nm!='glas': c,_=cv2.findContours(keep,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(m); cv2.drawContours(f,c,-1,1,-1); al=np.where(cv2.erode(f,np.ones((5,5)))>0,255,al*f)
    cv2.imwrite(f'b2/{nm}.png',np.dstack([im,al.astype('u1')]))
a=cv2.imread('b1/light.png',-1); ys,xs=np.where(a[...,3]>60); x1=xs.max(); col=np.where(a[:,x1-3,3]>60)[0]; c0,c1=col.min(),col.max(); cy=(c0+c1)/2; ry=(c1-c0)/2+1; rx=34; Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; out=(X>x1-rx)&(((X-(x1-rx))/rx)**2+((Y-cy)/ry)**2>1); a[...,3][out]=0; cv2.imwrite('b2/lightr.png',a)
