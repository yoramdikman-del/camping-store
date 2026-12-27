from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2
M='/home/claude/cs-main/media/'
p=Image.open(M+'1005010034834079/img_01.jpg').convert('RGB');d=ImageDraw.Draw(p)
for q in[[(515,612),(800,560),(800,800),(515,800)],[(0,0),(420,0),(420,82),(0,82)]]:d.polygon(q,fill=(255,255,255))
a=np.asarray(p).astype(np.float32)/255;l=a.mean(2)
seat=Image.new('L',p.size,0);ImageDraw.Draw(seat).polygon([(112,100),(410,92),(445,120),(700,420),(690,440),(280,590),(250,560)],fill=255);seat=np.asarray(seat.filter(ImageFilter.GaussianBlur(4))).astype(np.float32)/255
al=np.clip((.80-l)/.55,0,1);al2=np.clip((.985-l)/.75,0,1);al=al*(1-seat)+np.maximum(al,al2)*seat
lg=Image.new('L',p.size,0);dd=ImageDraw.Draw(lg)
for q in[(641,479,453,598),(303,577,437,618),(442,613,360,679),(478,589,550,604),(442,166,368,484)]:dd.line(q,fill=255,width=13)
lg=np.asarray(lg.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255;lm=np.clip((.955-l)/.06,0,1)*lg
wall=((l<.62)*255).astype(np.uint8);wall=cv2.morphologyEx(wall,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));best=None
for sd in[(300,250),(250,400),(350,480),(200,200),(480,300)]:
    f=wall.copy();mk=np.zeros((802,802),np.uint8)
    if f[sd[1],sd[0]]:continue
    ar,_,_,_=cv2.floodFill(f,mk,sd,128);print(sd,ar)
    if ar<170000:best=(f==128) if best is None else best|(f==128)
mesh=cv2.GaussianBlur(cv2.dilate(best.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.2)
# צבע בלי ההשפעה של הרקע הלבן
c=np.clip((a-(1-al[...,None]))/np.maximum(al[...,None],.05),0,1);c=np.where(al[...,None]>.02,c,0)
c=c*(1-lm[...,None])+a*lm[...,None]*.92;al=np.maximum(al,lm);yy,xx=np.mgrid[0:800,0:800];wv=.30+.05*np.sin(xx*1.6)*np.sin(yy*1.6);ma=wv*mesh;g=np.array([.36,.33,.30],np.float32);na=al+ma*(1-al);c=(c*al[...,None]+g*(ma*(1-al))[...,None])/np.maximum(na[...,None],1e-3);al=na;o=np.dstack([c,al]);o=cv2.resize(o,None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC).clip(0,1)
o=o[160:1800,80:1840];print(o.shape)
Image.fromarray((o*255).astype(np.uint8)).save('chair.png')
t=cv2.imread('../tb.png',-1);n,lb,st,_=cv2.connectedComponentsWithStats((t[...,3]>40).astype(np.uint8));k=1+np.argmax(st[1:,4]);t[...,3]=np.where(lb==k,t[...,3],0);ys,xs=np.nonzero(t[...,3]>40);t=t[ys.min():ys.max()+1,xs.min():xs.max()+1]
cv2.imwrite('table.png',t);print(t.shape)
im=Image.open('chair.png');b=Image.new('RGBA',im.size,(200,150,90,255));b.alpha_composite(im);b.convert('RGB').resize((880,820)).save('cc.jpg')
