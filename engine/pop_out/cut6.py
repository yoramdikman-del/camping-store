src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
from PIL import Image
I=lambda p: cv2.cvtColor(np.array(Image.open('src/'+p).convert('RGB')),cv2.COLOR_RGB2BGR)
def go(im,name):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite('b2/'+name+'.png',np.dstack([im,(m*255).astype('u1')]))
Image.open('src/bag/6.jpg').convert('RGBA').save('b2/bagraw.png')
go(I('bag/main.jpg'),'bagmain'); go(I('bag/3.jpg'),'bagopen')
S4=I('selfie/4.jpg'); T4=S4.copy(); go(S4[395:1200,60:255],'stickf'); MM=np.zeros(S4.shape[:2],'u1'); MM[90:1580,816:836]=255; MM[:,790:860][95:125]=255; MM[1555:1580,790:860]=255; T4=cv2.inpaint(S4,MM,4,cv2.INPAINT_TELEA); go(T4[90:1590,190:1160],'tripod'); go(S4[1070:1250,890:1045],'remote')
o=[]
for n in 'bagraw bagmain bagopen stickf tripod remote'.split():
    a=cv2.imread(f'b2/{n}.png',-1); k=620/max(a.shape[:2]); h0=a.shape[:2]; a=cv2.resize(a,None,fx=k,fy=k); A=a[...,3:]/255; c=np.full((640,630,3),(60,160,60),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,n+str(h0),(4,635),0,.6,(255,255,255),1); o.append(c)
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])]))
