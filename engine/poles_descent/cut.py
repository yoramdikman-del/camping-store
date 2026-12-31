from PIL import Image; import numpy as np,cv2
from rembg import new_session,remove
s=new_session('isnet-general-use')
def cut(f,box,n=1,wipe=[]):
    im=Image.open(f).convert('RGB'); a=np.array(im)
    m=np.zeros(a.shape[:2],np.uint8)
    for x0,y0,x1,y1 in wipe: m[y0:y1,x0:x1]=255
    if m.any(): a=cv2.inpaint(a,m,7,cv2.INPAINT_TELEA)
    c=Image.fromarray(a).crop(box); r=np.array(remove(c,session=s)); k,l,st,_=cv2.connectedComponentsWithStats((r[...,3]>90).astype(np.uint8)); t=sorted(range(1,k),key=lambda j:-st[j,4])[:n]; r[...,3]=r[...,3]*cv2.dilate(np.isin(l,t).astype(np.uint8),np.ones((3,3))); return r
g=cut('grip.jpg',(0,285,470,1000)); g2=cut('lock.png',(22,330,778,1060)); g3=cut('tip.png',(24,390,520,1080),wipe=[(396,540,780,620),(400,600,530,612),(470,865,780,985),(455,640,780,700)])
for n,x in(('g',g),('l',g2),('t',g3)): Image.fromarray(x).save(n+'.png'); print(n,x.shape)
q=Image.new('RGB',(1500,760),(150,90,90)); X=0
for x in(g,g2,g3): i=Image.fromarray(x); q.paste(i,(X,0),i); X+=500 if X==0 else 620
q.save('q.jpg')
