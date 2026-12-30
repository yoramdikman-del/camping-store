import sys; sys.path.insert(0,'/home/claude/fix')
import numpy as np,wave,subprocess
from music import groove,rms,hpf,lp,sr
B=60/112; T=[0]
for b in [4,4,3,3,3,3,2,4,6,4]: T.append(T[-1]+b*B)
N=int(T[-1]*sr); m=groove(T[-1],112,21,45,'dor','funk',start=0,drums_from=99,fade=.05)[:N]; full=groove(T[-1]-T[2],112,22,45,'dor','funk',fade=1.0)
x=np.zeros((N,2)); i2=int(T[2]*sr); intro=m[:i2]; intro=np.stack([lp(intro[:,c],900) for c in(0,1)],1)*.55; q=int(.03*sr); intro[-q:]*=np.linspace(1,0,q)[:,None]; full=full*(.135/rms(full)); intro*=.06/max(1e-6,np.sqrt((intro**2).mean())); x[:i2]=intro; f=full[:N-i2]; x[i2:i2+len(f)]+=f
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
put(boom(),.0,.35); put(hiss(1.6),.45,.085)
for k in range(3): put(pumpst(),T[1]+k*.42*B,.30); put(pop(260+60*k),T[1]+k*.42*B,.10)
put(hiss(1.05),T[1]+1.55*B,.10); put(whoosh(.45),T[2]-.35,.22); put(boom(),T[2],.45)
for t in T[3:8]: put(whoosh(.36),t-.04,.13)
for t in T[3:6]: put(pop(620),t+.1,.16)
put(pop(560),T[8]+.05,.16); put(pop(720),T[8]+2*B,.26); put(boom(),T[8]+2*B,.28); put(pop(560),T[9]+.02,.18)
x=np.tanh(x*1.15)*.9; print('peak',np.abs(x).max(),'rms',20*np.log10(np.sqrt((x**2).mean())))
with wave.open('a.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes())
for m_,o in(('word','kit-reel'),('tt','kit-reel-tiktok')): subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{m_}.mp4','-i','a.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',f'/home/claude/{o}.mp4'],check=True)
