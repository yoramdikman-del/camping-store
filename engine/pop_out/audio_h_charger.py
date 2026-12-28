import re,sys,subprocess,zlib,wave,numpy as np
src=open('/home/claude/yoramdikman-del/camping-store/engine/build_video_reel.py').read().split('\n')
WD='.'; total=16.6; spec=dict(out='pop-gan65',music_style='pluck',music_prog='Em-C-G-D',music_bpm=118)
i0=next(i for i,l in enumerate(src) if l.startswith('dur = total')); i1=next(i for i,l in enumerate(src) if 'music.wav' in l and 'wave.open' in l)
exec('\n'.join(src[i0:i1+1]))
def pcm(p): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','44100','-f','f32le','-']),np.float32).reshape(-1,2).astype(float)
def rms(x): y=np.abs(x).max(1); y=x[y>.02]; return np.sqrt((y**2).mean())
N=int(total*sr); m=pcm('music.wav')[:N]; mix=np.zeros((N,2)); mix[:len(m)]=m*(.13/rms(m)); g=np.ones(N); vs=[]
A='/home/claude/voice-studio/audio/'
for f_,t in (('reel-photo-hot-charger-1', 0.1), ('reel-photo-hot-charger-2', 4.0), ('reel-bike-hot-site', 8.55), ('reel-bike-hot-follow', 12.85)):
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
whoosh(0,.75,.10,False); pop(.88,700,.25); whoosh(1.1,.6,.30); boom(1.6,.4); whoosh(3.6,.42,.22); boom(3.94,.32)
for t in(5.75,6.65,7.45): pop(t,560,.25)
whoosh(8.5,.75,.2,False); pop(10.0,640,.22); pop(12.75,560,.2)
for s,v in vs: mix[s:s+len(v)]+=v
mix=np.tanh(mix*1.15)*.86; k=int(.4*sr); mix[-k:]*=np.linspace(1,0,k)[:,None]
with wave.open('charger_h.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype('<i2').tobytes())
