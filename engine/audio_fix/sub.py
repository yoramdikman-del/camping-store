import json,subprocess,numpy as np,sys,os
from scipy.signal import stft,istft,fftconvolve
from scipy.ndimage import uniform_filter1d
SR=44100; VS='/home/claude/voice-studio/audio/'
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def analyse(f,clip,t0):
    a=pcm(f); v=pcm(VS+clip+'.mp3').mean(1); s=int(t0*SR); w=2000
    lo=max(0,s-w); y=a[lo:s+len(v)+w].mean(1); x=fftconvolve(np.diff(y),np.diff(v)[::-1],'valid'); i=int(np.argmax(np.abs(x))); off=lo+i
    n=min(len(v),len(a)-off); v=v[:n]
    pad=4096; seg=a[off-pad:off+n+pad] ; pl=seg.shape[0]
    vv=np.zeros(pl); vv[pad:pad+n]=v
    N=2048; kw=dict(fs=SR,nperseg=N,noverlap=N*3//4)
    _,_,V=stft(vv,**kw); out=np.zeros_like(seg); info=[]
    for c in(0,1):
        _,_,Y=stft(seg[:,c],**kw)
        num=(Y*np.conj(V)).sum(1); den=(np.abs(V)**2).sum(1)+1e-9; H=num/den
        # איטי: עדכון הגבר בזמן
        H=uniform_filter1d(H.real,5)+1j*uniform_filter1d(H.imag,5)
        Vh=H[:,None]*V; r=(uniform_filter1d((Y*np.conj(Vh)).real,41,axis=1))/(uniform_filter1d(np.abs(Vh)**2,41,axis=1)+1e-9); 
        g=np.median(r[5:180],axis=0); Rz=Y-Vh*g[None]
        _,o=istft(Rz,**kw); out[:,c]=o[:pl]; info.append((Y,Vh,Rz))
    return a,off,n,pad,seg,out,vv,info
def db(x): return 10*np.log10(np.mean(x**2)+1e-12)
if __name__=='__main__':
    R=json.load(open('R.json'))
    for u,r in R.items():
        if r['best'] and r['best'][0][0]>.5:
            if sys.argv[1:] and not any(z in r['best'][0][1] for z in sys.argv[1:]): continue
            b=r['best'][0]; a,off,n,pad,seg,out,vv,_=analyse(r['f'],b[1],b[2])
            fr=1024; E=lambda z:np.sqrt(np.mean(z[:len(z)//fr*fr].reshape(-1,fr)**2,1)+1e-12)
            ev=E(vv); act=ev>.25*ev.max(); qu=ev<.01*ev.max(); qu[:4]=0; qu[-4:]=0
            es,eo=E(seg.mean(1)),E(out.mean(1))
            L=lambda e,m:20*np.log10(np.median(e[m])) if m.sum() else 0
            pre=a[max(0,off-6*SR):off].mean(1)
            print(f"{b[1]:28s} voice {L(es,act):.1f} -> {L(eo,act):.1f} | pauses {L(eo,qu):.1f} n{qu.sum()} | tail {len(a)/SR-(off+n)/SR:.1f}")
