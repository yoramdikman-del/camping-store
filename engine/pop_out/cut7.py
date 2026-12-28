src=open('cut.py').read().split("os.makedirs")[0]; exec(src)
I=lambda p: cv2.imread('src/'+p)
def go(im,name):
    p=60; b=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE); m=matte(b)[p:-p,p:-p]; cv2.imwrite('b2/'+name+'.png',np.dstack([im,(m*255).astype('u1')]))
KA=I('kbag/img_01.jpg'); KB=I('kbag/img_02.jpg'); go(KA[190:965,80:1390],'kmain'); go(KB[325:900,270:1240],'kopen')
IT=dict(tab=(120,292,662,905),blow=(318,385,650,778),b1=(405,462,666,710),b2=(405,462,731,777),l1=(495,572,660,778),l2=(610,695,648,778),cam=(725,880,662,770),cab=(318,390,788,905),pow=(425,502,805,905),bud=(528,602,832,905),fil=(628,735,797,905),wal=(760,875,792,905))
for nn,(x0,x1,y0,y1) in IT.items(): go(KB[int(y0*1.5)-6:int(y1*1.5)+6,int(x0*1.5)-6:int(x1*1.5)+6],'k_'+nn)
o=[]
for nn in ['kmain','kopen']+['k_'+x for x in IT]:
    a=cv2.imread(f'b2/{nn}.png',-1); k=280/max(a.shape[:2]); h0=a.shape[:2]; a=cv2.resize(a,None,fx=k,fy=k); A=a[...,3:]/255; c=np.full((300,285,3),(120,80,40),np.uint8); h,w=a.shape[:2]; c[:h,:w]=c[:h,:w]*(1-A)+a[...,:3]*A; cv2.putText(c,nn+str(h0),(4,296),0,.4,(255,255,255),1); o.append(c)
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[:7]),np.hstack(o[7:14])]))
