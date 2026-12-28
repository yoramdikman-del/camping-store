import re; src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
L=cv2.imread('/tmp/s1.jpg')[0:592,280:650]
def go(im,name):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite(name,np.dstack([im,(m*255).astype('u1')]))
go(L,'cam/lamp.png')
for i in(1,2,4,5):
    im=cv2.imread(f'/tmp/mt/{i}.jpg'); 
    if i in(4,5): im=im[130:720].copy()
    if i==1: im=im[60:]; 
    go(im,f'bk/t{i}.png')
o=[]
for f in('cam/lamp.png','bk/t1.png','bk/t4.png','bk/t5.png','bk/t2.png'):
    a=cv2.imread(f,-1); print(f,a.shape); s=600/max(a.shape[:2]); a=cv2.resize(a,None,fx=s,fy=s); A=a[...,3:]/255; c=np.full((600,600,3),(60,160,60),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; o.append(c)
cv2.imwrite('sheet.jpg',np.hstack(o))
