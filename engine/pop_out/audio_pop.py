import json,re,sys,subprocess,zlib,wave,numpy as np
src=open('/home/claude/yoramdikman-del/camping-store/engine/build_video_reel.py').read().split('\n')
import os; ITEM=sys.argv[1]; OUT=ITEM+('_tt' if os.environ.get('SITE') else ''); NP='reel-photo-hot-' if ITEM in('strap','grip','mag','selfie','kbag','lens','rem','mic','clip') else 'reel-camp-hot-' if ITEM=='vestc' else 'reel-bike-hot-'; J=json.load(open(OUT+'.json')); MUS=dict(bell=('bounce','C-G-Am-F',118),light=('electro','Dm-Bb-C-Am',122),sensor=('drive','Am-F-C-G',126),strap=('chill','F-G-Em-Am',100),rat=('electro','Em-C-G-D',128),pump=('drive','Em-C-G-D',118),cage=('bounce','Am-F-C-G',122),saddle=('chill','C-G-Am-F',104),grip=('pluck','F-G-Em-Am',114),mag=('electro','F-G-Em-Am',120),vestc=('drive','Dm-Bb-C-Am',106),bag=('chill','Am-F-C-G',108),mtool=('bounce','Em-C-G-D',124),selfie=('pluck','C-G-Am-F',116),kbag=('bounce','Am-F-C-G',112),lens=('electro','C-G-Am-F',118),rem=('chill','Em-C-G-D',110),mic=('drive','F-G-Em-Am',120),clip=('pluck','Am-Dm-E-Am',116),vest=('pluck','Dm-Bb-C-Am',108))[ITEM]
WD='.'; total=J['TOT']; spec=dict(out='pop-'+ITEM,music_style=MUS[0],music_prog=MUS[1],music_bpm=MUS[2])
i0=next(i for i,l in enumerate(src) if l.startswith('dur = total')); i1=next(i for i,l in enumerate(src) if 'music_'+str(__import__('os').getpid())+'.wav' in l and 'wave.open' in l)
exec('\n'.join(src[i0:i1+1]))
def pcm(p): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','44100','-f','f32le','-']),np.float32).reshape(-1,2).astype(float)
def rms(x): y=np.abs(x).max(1); y=x[y>.02]; return np.sqrt((y**2).mean())
N=int(total*sr); m=pcm('music_'+str(__import__('os').getpid())+'.wav')[:N]; mix=np.zeros((N,2)); mix[:len(m)]=m*(.13/rms(m)); g=np.ones(N); vs=[]
A='/home/claude/voice-studio/audio/'
S=J['S']; FX=J['FX']
for f_,t in ((NP+ITEM+'-1',S[0]),(NP+ITEM+'-2',S[1]),(J['w'],S[2]),('reel-bike-hot-follow',S[3])):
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
def ding(t,a):
    n=int(1.6*sr); x=np.arange(n)/sr; s=int(t*sr); y=sum(q*np.sin(2*np.pi*f*x)*np.exp(-x*d) for f,q,d in((2350,1,3.2),(2362,.6,3),(4710,.5,6),(6320,.3,9),(8900,.15,14)))*a; y=y[:max(0,N-s)]; mix[s:s+len(y)]+=y[:,None]
def wind(t,d,a):
    n=int(d*sr); x=np.linspace(0,1,n); F=np.fft.rfft(R.standard_normal(n)); fr=np.fft.rfftfreq(n,1/sr); y=np.fft.irfft(F*np.exp(-((fr-600)/350)**2),n); y=y/np.abs(y).max()*np.sin(np.pi*x)*(.7+.3*np.sin(x*18)); s=int(t*sr); mix[s:s+n]+=(y*a)[:,None]
whoosh(0,.75,.10,False); pop(.88,700,.25); whoosh(1.1,.6,.28); boom(1.6,.35 if ITEM!='light' else .15)
for t in FX.get('ding',[]): ding(t,.13)
for t in FX.get('click',[]): click(t,.45); boom(t+.05,.25)
for t in FX.get('tick',[]): click(t,.12,1700)
for t in FX.get('wind',[]): wind(t,2.0,.22)
for t in FX.get('warm',[]): whoosh(t,.9,.18); boom(t+.3,.3)
for t,d in FX.get('noise',[]):
    n=int(d*sr); x=np.linspace(0,1,n); z=np.convolve(R.standard_normal(n),np.ones(6)/6,'same')*(.6+.4*np.sin(x*50)); s=int(t*sr); mix[s:s+n]+=(z*np.clip(np.minimum(x/.1,(1-x)/.06),0,1)*.07)[:,None]
for t in FX.get('thud',[]): boom(t,.6); click(t,.3,900); whoosh(t,.5,.2)
for t in FX.get('shut',[]): click(t,.4,3200); click(t+.07,.5,1900); click(t+.12,.3,2600)
for t,d in FX.get('hum',[]):
    n=int(d*sr); x=np.arange(n)/sr; ph=2*np.pi*np.cumsum(90+70*x/d)/sr; y=(np.sign(np.sin(ph))*.4+np.sin(ph*2)*.4)*np.minimum(1,np.minimum(x/.1,(d-x)/.03)); y=np.convolve(y,np.ones(12)/12,'same'); s=int(t*sr); mix[s:s+n]+=(y*.07)[:,None]
pop(S[1],560,.2); whoosh(J['TB']-.05,.7,.2,False); pop(S[2],640,.25); pop(J['TE'],560,.2)
for s,v in vs: mix[s:s+len(v)]+=v
mix=np.tanh(mix*1.15)*.86; k=int(.4*sr); mix[-k:]*=np.linspace(1,0,k)[:,None]
with wave.open(OUT+'_mix.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype('<i2').tobytes())
