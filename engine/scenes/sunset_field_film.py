import cv2,numpy as np,subprocess
M='/home/claude/cs-main/media/';V='/mnt/user-data/uploads/c461484b-Video_01.mp4';F=30;S=1080
rd=lambda p:cv2.imread(p)
def grade(im):
    a=im.astype(np.float32)/255;a=a**.86;g=a.mean(2,keepdims=True);a=g+(a-g)*1.08;a=np.clip(a,0,1)
    h,w=a.shape[:2];y=np.linspace(0,1,h)[:,None,None];sky=np.clip((.30-y)/.22,0,1);a=a*(1-sky*np.array([.16,.07,.0]))   # שמיים חמים יותר למעלה
    b=cv2.GaussianBlur(np.clip(a-.82,0,1).astype(np.float32),(0,0),45);a=np.clip(a+b*.9,0,1)
    return cv2.resize((a*255).astype(np.uint8),(2160,2160),interpolation=cv2.INTER_LANCZOS4)
s1,s2=grade(rd('b/f1.png')),grade(rd('b/f2.png'));cv2.imwrite('g2.jpg',cv2.resize(s2,(900,900)))
ease=lambda t:1-(1-min(max(t,0),1))**3
def view(im,cx,cy,w):
    x=min(max(cx-w/2,0),im.shape[1]-w);y=min(max(cy-w/2,0),im.shape[0]-w);z=S/w
    return cv2.warpAffine(im,np.float32([[z,0,-x*z],[0,z,-y*z]]),(S,S),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC)
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1080','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv420p','src.mp4'],stdin=subprocess.PIPE)
wr=lambda f:out.stdin.write(f.astype(np.uint8).tobytes())
D=[5.5,4.9,4.4,4.8,5.4]
def mix(a,b,t):return cv2.addWeighted(a,1-t,b,t,0)
N=int(D[0]*F)
for i in range(N):
    p=i/N;q=p*p*(3-2*p);wr(view(s1,1230-430*q,1000+60*q,2100-700*q))
wt=cv2.resize(rd(M+'1005010034834079/img_01.jpg'),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
n1=int(2.3*F);N=int(D[1]*F)
for i in range(n1):wr(view(s1,760+90*i/n1,1210+60*i/n1,1180-90*i/n1))
for i in range(N-n1):
    e=ease((i/F-.5)/1.3);wr(view(wt,800+430*e,800+350*e,1600-560*e))
nt=rd(M+'1005006437029547/img_06.jpg');n1=int(1.9*F);N=int(D[2]*F)
for i in range(n1):
    a=ease((i/F-.1)/.6);wr(view(mix(s1,s2,a),1180+120*i/n1,1260+30*i/n1,1800-240*i/n1))
for i in range(N-n1):p=i/(N-n1);wr(view(nt,400,400,800-90*p))
cl=[(4.6,1.1,160),(8.2,1.1,130),(25.6,1.0,150),(30.2,1.6,110)];tot=0
for j,(s,d,x) in enumerate(cl):
    q=int(round(d*F));tot+=q;sp=1.5 if j<3 else 1
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(s),'-i',V,'-vf',f'crop=640:540:{x}:0,setpts=PTS/{sp},fps=30,scale=1080:912:flags=lanczos','-frames:v',str(q),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(r,np.uint8).reshape(-1,912,1080,3);assert len(fr)==q
    for f in fr:
        b=cv2.GaussianBlur(cv2.resize(f,(270,270)),(0,0),14);b=cv2.convertScaleAbs(cv2.resize(b,(S,S)),alpha=.75);b[84:996]=f;wr(b)
print(tot,D[3]*F)
N=int(D[4]*F)
for i in range(N):p=i/N;wr(view(s2,1090,1090,1700+440*ease(p*1.1)))
out.stdin.close();out.wait()
import json
A='/home/claude/voice-studio/audio/reel-camp-';caps=[None,'כיסא ששוקל פחות מ-800 גרם','ולידו שולחן קטן לקפה','נארזים קטן, נפתחים בלי כלים','יותר מ-1,000 נמכרו מכל אחד'];seg=[];t=0
for i,d in enumerate(D):
    e={'t':[round(t,3),round(t+d,3)],'voice':A+f'restcorner-0{i+1}.mp3'};t+=d
    if caps[i]:e['cap']=caps[i]
    else:e.update(hook=['מתחשק לשבת בנוח','אחרי יום של הליכה?'],hook_size=88)
    seg.append(e)
base=dict(kit_dir='/home/claude/brand/camping',layout='square',vh=1080,sq_y=440,hook_y=185,cap_gap=50,src='/home/claude/rc/src.mp4',segments=seg,follow_voice=A+'flextail-follow.mp3',follow_dur=4.3,music_style='chill',music_prog='Am-F-C-G',music_bpm=92,music_transpose=-1,music_seed=27)
json.dump({**base,'workdir':'/home/claude/rc/w1','out':'/home/claude/rc/westtune_corner.mp4','keyword':'צבי','cta_voice':A+'word-tzvi.mp3','cta_dur':6.1},open('spec_westtune.json','w'),ensure_ascii=False,indent=1)
json.dump({**base,'workdir':'/home/claude/rc/w2','out':'/home/claude/rc/westtune_corner_tiktok.mp4','cta_mode':'site','site':'myripo.com/camping-store','cta_voice':'/home/claude/voice-studio/audio/reel-bike-site.mp3','cta_dur':4.2},open('spec_westtune_tiktok.json','w'),ensure_ascii=False,indent=1)
