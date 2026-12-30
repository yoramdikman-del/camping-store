import sys
src=open('/home/claude/camping-store/engine/kit_reel/reel.py').read().split('# --- ערכה')[0]
src=src.replace("BPM=112","BPM=120").replace("beats=[4,4,3,3,3,3,2,4,6,4]","beats=[5,5,4,4,4,3,6,6,4]"); exec(src)
R=np.random.default_rng(1); U='/mnt/user-data/uploads/'; WORD='חבצלת'
def L(f,box=None,ink=None):
    a=cv2.imread(U+f+'-image.jpg')
    if ink: m=np.zeros(a.shape[:2],np.uint8); x0,y0,x1,y1=ink; m[y0:y1,x0:x1]=255; a=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA); g=cv2.GaussianBlur(a,(0,0),14); q=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),10)[...,None]; a=(a*(1-q)+g*q).astype(np.uint8)
    if box: x0,y0,x1,y1=box; a=a[y0:y1,x0:x1]
    a=cv2.resize(a,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),1.6); return cv2.addWeighted(a,1.45,b,-.45,0)
P={'rider':L('2728e55b',ink=(40,30,385,205)),'grey':L('397718ee',(50,640,1225,2475)),'bag':L('7a2bcd9e',(62,725,1438,2880)),'forest':L('9e3617dd',(42,562,980,2032)),'ref':L('e26b3def',(0,545,1500,1500)),'white':L('e4e8374b',ink=(30,25,390,205))}
def cam(n,cx,cy,w,sy=960):
    a=P[n]; h_,w_=a.shape[:2]; q=W/w/1.6; M=np.float32([[q,0,540-cx*1.6*q],[0,q,sy-cy*1.6*q]]); return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if q<.7 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if n=='ref' else cv2.BORDER_REFLECT_101).astype(np.float32)
wh=(255,255,255); C=lambda a,b,s=112,s2=84:(label(a,s,wh),label(b,s2,LIME))
H1=C('מי סוחב את התיק,','אתם או האופניים?',108,108)
CAPS={'grey':C('סבל אחורי','של ROCKBROS',128,96),'bag':C('לתיק ולקניות','עד 25 ק״ג, לפי היצרן',120,80),'forest':C('מגן בצדדים','מרחיק את התיק מהגלגל',120,80),'ref':C('מחזיר אור','אדום, מאחור',120,92)}
FT=label('לפני שמזמינים',84,wh); F1=label('מודדים את מוט האוכף',72,INK,LIME+(255,),pad=(40,20)); F2=label('בודקים מידת גלגל וצמיג',72,INK,LIME+(255,),pad=(40,20)); F3=label('לציוד בלבד, לא להרכבת ילדים',62,wh,(0,0,0,190),pad=(36,20),w=700)
Q1=label('רוצים את הקישור?' if MODE=='word' else 'רוצים כזה על האופניים?',98 if MODE=='word' else 88,wh); Q2=label('כתבו בתגובה' if MODE=='word' else 'הכתובת להקלדה',70,wh,w=700)
Q3=label(WORD,170,INK,LIME+(255,),pad=(80,26),r=54) if MODE=='word' else label('myripo.com/bike-store',78,INK,LIME+(255,),pad=(44,28),r=44,ltr=True); Q4=label('ונשלח לכם בהודעה פרטית',62,wh,w=700)
E1=[label('אהבתם?',140,wh),label('תעקבו אחרינו',104,LIME),label('לעוד תוכן מעניין',98,LIME)]
Yv=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; TOPD=1-.66*np.clip((.42-Yv)/.30,0,1)**.8; BOTD=1-.62*np.clip((Yv-.52)/.2,0,1)
def cap2(img,pr,t,a,b,y,gap=140):
    e=back(seg(t,a,a+.24)); o=1-seg(t,b-.1,b); put(img,pr[0],540,y,max(.03,.6+.4*e),min(1,seg(t,a,a+.1))*o); e2=eo(seg(t,a+.16,a+.42)); put(img,pr[1],540,y+gap+int(34*(1-e2)),1,e2*o)
# מצלמה לכל סצנה: (תמונה, מרכז ורוחב בהתחלה, בסוף)
SH=[('rider',(830,760,800),(780,790,740)),('rider',(560,900,620),(470,880,540)),('grey',(600,960,1130),(600,900,960)),('bag',(690,930,1180),(690,880,1080)),('forest',(440,640,840),(430,560,700)),('ref',(880,330,760),(885,310,560)),('white',(760,870,950),(760,850,860))]
SY=[960,960,1060,980,1080,1060,960]
def view(i,t):
    n,a,b=SH[i]; u=seg(t,T[i],T[i+1]); u=u*.75+.25*eio(u); return cam(n,*[p+(q-p)*u for p,q in zip(a,b)],SY[i])
def scene(t):
    i=max(k for k in range(len(T)-1) if t>=T[k]) if t<TOT else len(T)-2
    if i<7:
        img=view(i,t); d=.26
        if i>=1 and t<T[i]+d:   # מעבר: דחיפה מהירה עם טשטוש
            if i==1:
                q=eio(seg(t,T[1],T[1]+.5)); 
            else:
                q=eo((t-T[i])/d); off=int(W*(1-q))*(1 if i%2 else -1); old=view(i-1,T[i]-1e-3); k=int(70*(1-q))*2+1
                M=np.zeros_like(img)
                if off>0: M[:,off:]=img[:,:W-off]; M[:,:off]=old[:,W-off:] if off<W else old
                elif off<0: M[:,:W+off]=img[:,-off:]; M[:,W+off:]=old[:,:-off]
                else: M=img
                img=cv2.blur(M,(k,1)) if k>1 else M
        if i==1:   # מעבר חלק מהרוכב אל התיק שעל הסבל
            q=eio(seg(t,T[1],T[1]+.55)); a=SH[0][2]; b=[p+(z-p)*seg(t,T[1],T[2]) for p,z in zip(SH[1][1],SH[1][2])]; img=cam('rider',*[p+(z-p)*q for p,z in zip(a,b)],960)
        if i<2:
            img*=BOTD
            if t<.12: put(img,H1[0],540,1290)
            elif t<T[1]: cap2(img,H1,t,.0,T[1]+9,1290)
            else: put(img,H1[0],540,1290,1,1-seg(t,T[2]-.1,T[2])); put(img,H1[1],540,1430,1+.05*max(0,math.sin((t-T[1])*math.pi/B)),1-seg(t,T[2]-.1,T[2]))
        elif i<6: img*=TOPD; cap2(img,CAPS[SH[i][0]],t,T[i]+.1,T[i+1],270)
        else:
            img=img*.42; a=T[6]; put(img,FT,540,560,1,eo(seg(t,a+.1,a+.35))); 
            for n,(l,y) in enumerate(((F1,740),(F2,900),(F3,1080))): put(img,l,540,y,max(.03,back(seg(t,a+.35+.45*n,a+.63+.45*n))),1)
        return img
    img=cam('grey',600,900,1100-40*seg(t,T[7],TOT),1060); img=cv2.resize(cv2.GaussianBlur(cv2.resize(img,(W//4,H//4)),(0,0),4),(W,H))*.42
    if t<T[8]:
        a0=T[7]; o=1-seg(t,T[8]-.12,T[8]); put(img,Q1,540,560,max(.03,back(seg(t,a0+.05,a0+.33))),o); put(img,Q2,540,740,1,o*eo(seg(t,a0+B,a0+B+.25))); a=a0+2*B
        put(img,Q3,540,950,max(.03,back(seg(t,a,a+.3))*(1+.025*math.sin((t-a)*2*math.pi/B)*(t>a+.3))),o*(t>a))
        if MODE=='word': put(img,Q4,540,1150,1,o*eo(seg(t,a+B,a+B+.25)))
    else:
        for n,(l,y) in enumerate(zip(E1,(700,880,1010))): put(img,l,540,y,max(.03,back(seg(t,T[8]+.09*n,T[8]+.09*n+.3))),1)
    return img
GR=[cv2.resize(R.normal(0,1.6,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(7)]
fr=lambda n: np.clip(scene(n/FPS)+GR[n%7],0,255).astype(np.uint8)
if 'test' in sys.argv:
    ts=[.03,1.2,2.9,4.6,T[2]+.1,T[2]+1.4,T[3]+1.4,T[4]+1.4,T[5]+1.0,T[6]+2.2,T[7]+2.4,T[8]+1]
    fs=[cv2.resize(fr(int(x*30)),(324,576),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite('sheet.jpg',np.vstack([np.hstack(fs[:6]),np.hstack(fs[6:])]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_{MODE}.tmp.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(int(TOT*FPS)): p.stdin.write(fr(n).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'v_{MODE}.tmp.mp4',f'v_{MODE}.mp4'); print(TOT)
