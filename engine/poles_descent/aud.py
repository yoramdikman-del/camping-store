import numpy as np,subprocess,wave
sr=44100
def make(T,out):
    N=int(T*sr);t=np.arange(N)/sr;rng=np.random.default_rng(4)
    m=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss 22.8715 -t {T+.2} -i /home/claude/voice-studio/music/yoram-california-81.mp3 -ac 2 -ar 44100 -f f32le -',shell=True,stdout=-1).stdout,np.float32).reshape(-1,2)[:N].astype(float)
    x=m*np.interp(t,[0,1.3,1.42,1.5,T-1,T],[1,1,.25,1,1,0])[:,None]
    def put(s,at,v):
        i=int(at*sr);s=s[:max(0,N-i)];x[i:i+len(s)]+=(s*v)[:,None]
    def soft(d,c,pk=.5):
        k=int(d*sr);z=rng.normal(0,1,k);Z=np.fft.rfft(z);f=np.fft.rfftfreq(k,1/sr);z=np.fft.irfft(Z*(f/200)**2/(1+(f/200)**2)/(1+(f/c)**3),k);z/=np.abs(z).max();u=np.linspace(0,1,k);return z*np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.5)
    def click(f0,d=.05): k=int(d*sr);u=np.arange(k)/sr;return (np.sin(2*np.pi*f0*u)+.6*np.sin(2*np.pi*f0*2.71*u)+rng.normal(0,.5,k)*np.exp(-u*300))*np.exp(-u*90)
    def boom(): k=int(.55*sr);u=np.arange(k)/sr;return np.sin(2*np.pi*(44*u+30*(1-np.exp(-u*20))/20*4))*np.exp(-u*7)
    put(soft(.3,2500,.7),0,.3);put(click(260,.12),.22,.55);put(soft(.35,3000,.7),1.2,.45);put(soft(.6,1800,.6),1.5,.5)
    put(soft(.6,1700,.5),4.0,.35);put(click(1500),5.25,.55);put(click(900),5.33,.45)
    put(soft(1.3,2200,.6),6.85,.45)
    for i in range(12): put(click(1900+40*i,.025),7.0+1.05*(i/11)**.8,.14)
    put(click(620),7.42,.3);put(click(700),7.78,.3);put(soft(.35,2400,.8),10.2,.4);put(boom(),10.5,.8);put(soft(.5,1200,.08),10.5,.5);put(soft(.4,2400,.7),12.5,.35);put(click(520,.09),13.2,.4);put(click(560,.09),13.29,.4)
    x=np.tanh(x*1.2)*.92
    with wave.open(out,'wb') as q: q.setnchannels(2);q.setsampwidth(2);q.setframerate(sr);q.writeframes((x*32767).astype('<i2').tobytes())
make(18.0,'a1.wav');make(16.5,'a2.wav')
