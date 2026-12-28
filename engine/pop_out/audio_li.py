import re,sys,subprocess,zlib,wave,numpy as np
src=open('/home/claude/yoramdikman-del/camping-store/engine/build_video_reel.py').read().split('\n')
WD='.'; total=20.4; spec=dict(out='pop-li',music_style='drive',music_prog='F-G-Em-Am',music_bpm=112)
i0=next(i for i,l in enumerate(src) if l.startswith('dur = total')); i1=next(i for i,l in enumerate(src) if 'music.wav' in l and 'wave.open' in l)
exec('\n'.join(src[i0:i1+1]))
def pcm(p): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','44100','-f','f32le','-']),np.float32).reshape(-1,2).astype(float)
def rms(x): y=np.abs(x).max(1); y=x[y>.02]; return np.sqrt((y**2).mean())
N=int(total*sr); m=pcm('music.wav')[:N]; mix=np.zeros((N,2)); mix[:len(m)]=m*(.13/rms(m)); g=np.ones(N); vs=[]
A='/home/claude/voice-studio/audio/'
for f_,t in (('li-popout-01',.15),('li-popout-02',3.15),('li-popout-03',7.9),('li-popout-04',12.65),('li-popout-05',16.7)):
    v=pcm(A+f_+'.mp3'); v*=.16/rms(v); s=int(t*sr); v=v[:N-s]; g[s:s+len(v)]=.3; vs.append((s,v)); print(f_,t,round(t+len(v)/sr,2))
k=int(.15*sr); g=np.convolve(np.pad(g,k//2,'edge'),np.ones(k)/k,'valid')[:N]; mix*=g[:,None]
R=np.random.default_rng(3)
def whoosh(t,d,a,up=True):
    n=int(d*sr); x=np.linspace(0,1,n); F=np.fft.rfft(R.standard_normal(n)); out=np.zeros(n)
    fr=np.fft.rfftfreq(n,1/sr)
    for j in range(8):
        c=300*2**((j if up else 7-j)*.6); b=np.fft.irfft(F*np.exp(-((np.log2(fr+1)-np.log2(c))**2)/.25),n); out+=b/np.abs(b).max()*np.exp(-((x-(j+.5)/8)/.13)**2)
    s=int(t*sr); out=out/np.abs(out).max()*a; mix[s:s+n]+=out[:N-s,None]
def pop(t,f0,a):
    n=int(.12*sr); x=np.arange(n)/sr; s=int(t*sr); mix[s:s+n]+=(np.sin(2*np.pi*(f0*x+f0*2*x*x))*np.exp(-x*38)*a)[:,None]
def boom(t,a):
    n=int(.5*sr); x=np.arange(n)/sr; s=int(t*sr); mix[s:s+n]+=(np.sin(2*np.pi*(45*x+4*(1-np.exp(-x*22))))*np.exp(-x*8)*a)[:,None]

def click(t,a,f=2600):
    n=int(.06*sr); x=np.arange(n)/sr; s=int(t*sr); mix[s:s+n]+=((np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.51*x)+.5*R.standard_normal(n))*np.exp(-x*110)*a)[:,None]
def rain(t,d,a):
    n=int(d*sr); x=np.linspace(0,1,n); z=np.diff(np.r_[0,R.standard_normal(n)]); s=int(t*sr); mix[s:s+n]+=(z*np.clip(np.minimum(x/.15,(1-x)/.2),0,1)*a)[:,None]
for t in(1.35,1.5,2.3,2.45): click(t,.10,1800)
whoosh(3.1,.75,.25); click(4.2,.45); click(4.3,.25); boom(4.4,.3); click(5.75,.35); click(6.25,.35); click(6.75,.35)
whoosh(7.65,.7,.28); boom(7.8,.3); click(10.22,.5,3100); click(10.28,.35,2300); boom(10.25,.3)
for t in(10.6,10.95,11.3): click(t,.28); pop(t+.05,520,.16)
whoosh(12.4,.5,.2,False); pop(16.55,560,.22)
for s,v in vs: mix[s:s+len(v)]+=v
mix=np.tanh(mix*1.15)*.86; k=int(.4*sr); mix[-k:]*=np.linspace(1,0,k)[:,None]
with wave.open('li_mix.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype('<i2').tobytes())
