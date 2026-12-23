import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(line_buffering=True)
FN='/home/claude/camping-store/engine/brand/fonts/Heebo[wght].ttf'
A='/home/claude/voice-studio/audio/'
def font(s):
  f=ImageFont.truetype(FN,s); f.set_variation_by_axes([800]); return f
def txt(s,w,h):  # white text mask fitted to w x h
  z=h
  while font(z).getlength(s)>w: z-=1
  im=Image.new('L',(w,h)); ImageDraw.Draw(im).text((w//2,h//2),s,font=font(z),fill=255,anchor='mm'); print(s,z); return np.array(im)/255.
def pcm(f,sr=44100,ch=2): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-']),np.float32).reshape(-1,ch).copy()
# voice tail "הכתובת של החנות על המסך"
s=pcm(A+'reel-bike-site.mp3',ch=1)[:,0]; e=np.sqrt(np.convolve(s*s,np.ones(2205)/2205,'same')); q=e<.012
best=(0,0);i=22050
while i<len(q)-44100:
  if q[i]:
    j=i
    while j<len(q) and q[j]: j+=1
    if j-i>best[1]-best[0]: best=(i,j)
    i=j
  i+=1
print('pause',best[0]/44100,best[1]/44100,len(s)/44100)
TAIL=s[max(0,best[1]-1500):]
def audio(src,mp3,at,out):
  a=pcm(src); v=pcm(A+mp3,ch=1)[:,0]
  k0=int(at*44100)
  # exact alignment
  m=a.mean(1); seg=m[k0-4410:k0+len(v)+4410]; n=2**20
  c=np.fft.irfft(np.fft.rfft(seg,n)*np.conj(np.fft.rfft(v,n)),n)[:8820]; k=k0-4410+int(np.argmax(c))
  # last phrase of this line = after its last long pause
  e=np.sqrt(np.convolve(v*v,np.ones(2205)/2205,'same')); q=e<.012; P=[];i=22050
  while i<len(q):
    if q[i]:
      j=i
      while j<len(q) and q[j]: j+=1
      if j-i>6600 and j<len(q)-44100: P.append((i,j))
      i=j
    i+=1
  print(mp3,'pauses',[(round(x/44100+k/44100,2),round(y/44100+k/44100,2)) for x,y in P])
  st=P[-1][0]+(P[-1][1]-P[-1][0])//2
  for ch in (0,1):
    x=a[k:k+len(v),ch].copy(); 
    # 33-tap LS filter
    T=33;V=np.stack([np.roll(v,d-T//2) for d in range(T)],1).astype(np.float64); Y=x[st:st+V.shape[0]-st]
    w=np.linalg.lstsq(V[st:len(x)],Y.astype(np.float64),rcond=None)[0]
    r=x[st:]-(V[st:len(x)]@w); print('residual/voice dB',round(20*np.log10(np.std(r)/np.std(x[st:])),1))
    f=np.minimum(1,np.arange(len(r))/441.); f=np.minimum(f,f[::-1]); a[k+st:k+st+len(r),ch]=x[st:]*(1-f)+r*f
  g=abs(np.dot(V[st:,T//2],x[st:]))/np.dot(v[st:],v[st:]); 
  p=k+P[-1][1]-600; a[p:p+len(TAIL)]+=(TAIL*g)[:,None]; print('gain',g,'new voice',p/44100,(p+len(TAIL))/44100)
  np.clip(a,-.97,.97).astype(np.float32).tofile('a.raw')
  subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','44100','-ac','2','-i','a.raw',out],check=True)
def video(n,url,mode,box,tt,rng,out,aud=None):
  src=f'v/{n}.mp4'; cap=cv2.VideoCapture(src); fps=30; W,H=1080,1920
  enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',aud or src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p']+(['-c:a','aac','-b:a','192k'] if aud else ['-c:a','copy'])+['-movflags','+faststart',out],stdin=subprocess.PIPE)
  x0,y0,x1,y1=box
  if mode=='text':
    c2=cv2.VideoCapture(src); c2.set(cv2.CAP_PROP_POS_FRAMES,int(tt*30)); ref=c2.read()[1]
    tm=ref[y0:y1,x0:x1].copy(); g=cv2.cvtColor(tm,cv2.COLOR_BGR2GRAY); sd=g.std()
    M=np.pad(txt(url,x1-x0-10,y1-y0),((0,0),(5,5)))
  else:
    pw,ph=900,176; px,py=(W-pw)//2,1411
    im=Image.new('RGB',(pw*2,ph*2)); ma=Image.new('L',(pw*2,ph*2)); ImageDraw.Draw(ma).rounded_rectangle([0,0,pw*2-1,ph*2-1],ph,fill=255); ma=np.array(ma.resize((pw,ph)))/255.
    M=np.pad(txt(url,pw-110,ph),((0,0),(55,55)))
  f=0;hit=0
  while True:
    ok,fr=cap.read()
    if not ok: break
    t=f/30
    if rng[0]<=t<=rng[1]:
      if mode=='text':
        pad=cv2.copyMakeBorder(cv2.cvtColor(fr[y0-6:y1+6],cv2.COLOR_BGR2GRAY),0,0,700,700,cv2.BORDER_REPLICATE)
        r=cv2.matchTemplate(pad,g,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
        z=cv2.matchTemplate(pad,g,cv2.TM_CCOEFF_NORMED)[:,x0+690:x0+711].max()
        if mx<.5 and z>.2: mx=z; loc=(x0+700,6)
        if mx>.2:
          hit+=1; dx=loc[0]-700-x0; dy=loc[1]-6
          X0,X1=max(0,x0+dx),min(W,x1+dx); 
          if X1-X0>30:
            pt=fr[y0+dy:y1+dy,X0:X1].astype(np.float32); al=min(1,cv2.cvtColor(pt.astype(np.uint8),cv2.COLOR_BGR2GRAY).std()/max(1,g[:,X0-x0-dx:X1-x0-dx].std()))
            l=pt[:,:3].mean(1,keepdims=True) if X0>0 else pt[:,-3:].mean(1,keepdims=True); rr=pt[:,-3:].mean(1,keepdims=True) if X1<W else l
            u=np.linspace(0,1,X1-X0)[None,:,None]; bg=l*(1-u)+rr*u
            m=(M[:,X0-x0-dx:X1-x0-dx]*al)[...,None]; fr[y0+dy:y1+dy,X0:X1]=np.clip(bg*(1-m)+255*m,0,255).astype(np.uint8)
      else:
        b=fr[1500:1510,440:640].astype(int); row=fr[1435:1560,400:680].astype(int)
        red=((row[...,2]>170)&(row[...,1]<80)&(row[...,0]<90)).mean()
        if red>.25:
          hit+=1; R=fr[py:py+ph,px:px+pw].astype(np.float32); c=np.array([52,38,214.]); p=c*(1-M[...,None])+255*M[...,None]
          fr[py:py+ph,px:px+pw]=(R*(1-ma[...,None])+p*ma[...,None]).astype(np.uint8)
    enc.stdin.write(fr.tobytes()); f+=1
  enc.stdin.close(); enc.wait(); print(out,'frames',f,'changed',hit)
C='myripo.com/camping-store'; P='myripo.com/photo-store'; B='myripo.com/bike-store'
video('013',C,'text',(150,1463,930,1580),31,(29,33),'sofirn-camp-tt2.mp4')
video('014',C,'pill',(0,0,0,0),0,(14.5,17.9),'naturehike-poles-camp-tt2.mp4')
video('003',B,'text',(200,1660,880,1760),18.8,(16,20),'coospo-bike-tt2.mp4')
audio('v/025.mp4','reel-photo-kfswab-05.mp3',18.39,'a25.wav'); video('025',P,'text',(150,1468,930,1585),21,(18,25),'kf-swab-photo-tt2.mp4','a25.wav')
audio('v/027.mp4','reel-photo-onego-05.mp3',21.82,'a27.wav'); video('027',P,'text',(150,1468,930,1585),24,(21.4,27.5),'pgytech-onego-photo-tt2.mp4','a27.wav')
