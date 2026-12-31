import re
s=open('cut2.py').read()
a=s.index('C={'); b=s.index("}\nt=[]")
s=s[:a]+"""C={'1005007681921140':(0,(.2,0,.8,1),1),'1005007407042386':(0,(.1,.06,.69,.7),1),'1005006391271428':(0,(0,.36,1,1),12),'1005006399848606':(0,(0,.36,1,1),12)"""+s[b:]
s=s.replace("    y,x=np.where(A>20)","    if i=='1005007681921140': a[...,3][a[...,:3].min(2)>150]=0; y0=int(a.shape[0]*.8); a[...,3]=np.where((np.arange(a.shape[0])[:,None]<y0)&(cv2.erode((a[...,:3].min(2)>95).astype(np.uint8),np.ones((3,3)))>0),0,a[...,3])\n    A=a[...,3]\n    y,x=np.where(A>20)").replace('cuts.jpg','cuts2.jpg')
exec(s)
