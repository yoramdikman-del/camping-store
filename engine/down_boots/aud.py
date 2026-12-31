import numpy as np,subprocess,wave,sys
sr=44100
def make(T,out):
    N=int(T*sr);t=np.arange(N)/sr;rng=np.random.default_rng(2)
    m=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss 27.6876 -t {T+.2} -i /home/claude/voice-studio/music/yoram-folk-120.mp3 -ac 2 -ar 44100 -f f32le -',shell=True,stdout=-1).stdout,np.float32).reshape(-1,2)[:N].astype(float)
    F=np.fft.rfft(m,axis=0);fr=np.fft.rfftfreq(N,1/sr);lo=np.fft.irfft(F/(1+(fr/300)**4)[:,None],N,axis=0)
    w=np.interp(t,[0,3.3,4.75,4.8,T],[1,1,.35,0,0])[:,None];lv=np.interp(t,[0,1.6,2.3,3.4,4.75,4.8,T-1,T],[.55,.55,.18,.25,.8,1,1,0])[:,None]
    x=(m*(1-w)+lo*w*1.6)*lv*1.05
    n=rng.normal(0,1,(N,2));Fn=np.fft.rfft(n,axis=0)
    def band(a,b):
        y=np.fft.irfft(Fn*((1/(1+(a/np.maximum(fr,1))**4))*(1/(1+(fr/b)**4)))[:,None],N,axis=0);return y/np.abs(y).max()
    wind=band(220,900);hi=band(1800,5200);g=.6+.4*np.sin(t*2.1)*np.sin(t*.9+1)
    ev=np.interp(t,[0,1.6,2.3,3.4,4.1,4.7,T],[1,1,.12,.16,.75,0,0]);x+=(wind*(ev*g*.75)[:,None])+hi*(ev*.13)[:,None]
    def put(s,at,v):
        i=int(at*sr);s=s[:max(0,N-i)];x[i:i+len(s)]+=(s*v)[:,None]
    def soft(d,c):
        k=int(d*sr);z=rng.normal(0,1,k);Z=np.fft.rfft(z);f=np.fft.rfftfreq(k,1/sr);z=np.fft.irfft(Z/(1+(f/c)**3),k);z/=np.abs(z).max();return z*np.sin(np.pi*np.linspace(0,1,k))**2
    # ניפוח ופתיחה
    put(soft(1.2,900)*np.linspace(.2,1,int(1.2*sr)),3.6,.7)
    k=int(.5*sr);u=np.arange(k)/sr;put(np.sin(2*np.pi*(46*u+26*(1-np.exp(-u*18))/18*4))*np.exp(-u*8),4.8,.75);put(soft(.3,2200),4.7,.5)
    put(soft(.6,1500),7.2,.45)
    for c in(9.8,11.8,13.8): put(soft(.5,1300),c-.25,.6)
    x=np.tanh(x*1.15)*.92;x*=np.interp(t,[0,.05],[.4,1])[:,None]
    with wave.open(out,'wb') as q: q.setnchannels(2);q.setsampwidth(2);q.setframerate(sr);q.writeframes((x*32767).astype('<i2').tobytes())
make(18.3,'a1.wav');make(16.8,'a2.wav')
