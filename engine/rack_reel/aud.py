import sys; sys.path.insert(0,'/home/claude/fix')
import numpy as np,wave,subprocess
from music import groove,rms,hpf,lp,sr
B=60/120; T=[0]
for b in [5,5,4,4,4,3,6,6,4]: T.append(T[-1]+b*B)
N=int(T[-1]*sr)
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(80-T[2]),'-t',str(T[-1]),'-i','/home/claude/mus/funk.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
x=np.zeros((N,2)); x[:len(raw)]=raw[:N]*.62; q=int(.7*sr); x[-q:]*=(np.linspace(1,0,q)**1.5)[:,None]; x[:200]*=np.linspace(0,1,200)[:,None]
R=np.random.default_rng(4)
def put(y,t,g=1):
    s=int(t*sr); y=y[:max(0,N-s)]; x[s:s+len(y)]+=(y*g)[:,None]
def hiss(d): n=int(d*sr); u=np.linspace(0,1,n); return hpf(R.standard_normal(n),3500)*np.minimum(u/.04,1)*(1-u)**.7
def whoosh(d,up=1):
    n=int(d*sr); u=np.linspace(0,1,n); F=np.fft.rfft(R.standard_normal(n)); fr=np.fft.rfftfreq(n,1/sr); o=np.zeros(n)
    for j in range(8): c=350*2**((j if up else 7-j)*.55); b=np.fft.irfft(F*np.exp(-((np.log2(fr+1)-np.log2(c))**2)/.25),n); o+=b/np.abs(b).max()*np.exp(-((u-(j+.5)/8)/.13)**2)
    return o/np.abs(o).max()
def boom(): n=int(.5*sr); u=np.arange(n)/sr; return np.sin(2*np.pi*(45*u+4*(1-np.exp(-u*22))))*np.exp(-u*8)
def pop(fq): n=int(.12*sr); u=np.arange(n)/sr; return np.sin(2*np.pi*(fq*u+fq*2*u*u))*np.exp(-u*38)
def pumpst(): n=int(.26*sr); u=np.linspace(0,1,n); return lp(R.standard_normal(n),1400)*np.sin(np.pi*u)**.6
put(whoosh(.5),T[1]-.05,.10); put(whoosh(.6),T[2]-.55,.16)
for t in T[2:7]: put(whoosh(.36),t-.04,.10)
put(boom(),T[2],.4)
for k in range(3): put(pop(600+60*k),T[6]+.4+.45*k,.18)
put(pop(560),T[7]+.05,.16); put(pop(720),T[7]+2*B,.26); put(boom(),T[7]+2*B,.28); put(pop(560),T[8]+.02,.18)
x=np.tanh(x*1.0)*.93; print('peak',np.abs(x).max(),'rms',20*np.log10(np.sqrt((x**2).mean())))
with wave.open('a.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes())
for m_,o in(('word','rack-reel'),('tt','rack-reel-tiktok')): subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{m_}.mp4','-i','a.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',f'/home/claude/{o}.mp4'],check=True)
