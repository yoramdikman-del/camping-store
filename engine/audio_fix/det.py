import json,glob,re,os,subprocess,hashlib,numpy as np
from scipy.signal import fftconvolve
P=[]
for br,pat in (('bike','JEgGfYBLVeKzDoYM9JbuUZ'),('camp','LNB6CLJvdtwJVqkqmARj5F'),('photo','LYEN96DcWJcuYiP6pm3Wjb'),('photo','12GfCXeJ2e1CG7BAucpuXPb')):
    f=[x for x in glob.glob('/tmp/claude-tool-results/*/*') if pat in x][0]
    for p in json.load(open(f))['data']: p['br']=br; P.append(p)
json.dump(P,open('posts.json','w'),ensure_ascii=False)
VS='/home/claude/voice-studio/'
clips={}
for m in glob.glob(VS+'audio/*.mp3'):
    k=os.path.basename(m)[:-4]; t=glob.glob(VS+f'scripts/{k}.*')
    s=open(t[0]).read() if t else ''
    if 'כתבו' in s or 'תכתבו' in s or '-word' in k or '-cta-' in k: clips[k]=(m,s.strip())
print(len(P),'posts',len(clips),'clips')
SR=8000
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def hp(x): return np.diff(np.r_[0,x])
C={k:hp(pcm(m)) for k,(m,s) in clips.items()}
use={}
for p in P:
    for u in p['media']:
        if u.endswith('.mp4'): use.setdefault(u,[]).append(p)
print(len(use),'videos'); R={}
for u,ps in use.items():
    f='v/'+u.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl','-s','-m','120','-o',f,u])
    a=pcm(f); best=[]
    if len(a)>SR:
        a=hp(a); e=np.cumsum(np.r_[0,a**2])
        for k,c in C.items():
            n=len(c)
            if n<4000 or n>=len(a): continue
            x=fftconvolve(a,c[::-1],'valid'); en=np.sqrt((e[n:]-e[:-n])[:len(x)]*np.sum(c**2))+1e-9; r=x/en; i=int(np.argmax(r)); best.append((float(r[i]),k,i/SR,n/SR))
        best.sort(reverse=True)
    w=[re.search(r'כתבו (?:בתגובה )?["״](.+?)["״]',p['text']) for p in ps]
    R[u]=dict(f=f,dur=len(a)/SR,best=best[:2],posts=[(p['br'],p['providers'][0]['network'],p['publicationDate']['dateTime'][:16],p['id'],p['draft'],(m.group(1) if m else '')) for p,m in zip(ps,w)])
    b=best[0] if best else (0,'-',0,0)
    print(f"{b[0]:.2f} {b[1]} @{b[2]:.2f}+{b[3]:.2f} dur{len(a)/SR:.1f}",[ (x[0],x[1][:2],x[2][5:],x[5],'D' if x[4] else '') for x in R[u]['posts']])
json.dump(R,open('R.json','w'),ensure_ascii=False)
