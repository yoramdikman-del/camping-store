import numpy as np,subprocess,wave
sr=44100; T=16.5; N=int(T*sr)
m=np.frombuffer(subprocess.run('ffmpeg -v error -ss 14.99 -t 16.6 -i /home/claude/voice-studio/music/yoram-strings-117.mp3 -ac 2 -ar 44100 -f f32le -',shell=True,stdout=-1).stdout,np.float32).reshape(-1,2)[:N].astype(float)
t=np.arange(N)/sr; x=m*np.interp(t,[0,.98,1.0,7.0,7.9,8.95,9.0,15.3,16.5],[1.6,1.6,1,1,.32,.32,1,1,0])[:,None]
R=np.random.default_rng(3)
def put(y,a,g):
    s=int(a*sr); y=y[:max(0,N-s)]; x[s:s+len(y)]+=(y*g)[:,None]
def bp(n,c,w=.5): F=np.fft.rfft(R.standard_normal(n)); f=np.fft.rfftfreq(n,1/sr); y=np.fft.irfft(F*np.exp(-((np.log2(f+1)-np.log2(c))**2)/w),n); return y/np.abs(y).max()
def whoosh(d,up=1):
    n=int(d*sr); u=np.linspace(0,1,n); o=sum(bp(n,350*2**((j if up else 7-j)*.55),.25)*np.exp(-((u-(j+.5)/8)/.13)**2) for j in range(8)); return o/np.abs(o).max()
def click(c,d=.03): n=int(d*sr); return bp(n,c)*np.exp(-np.linspace(0,7,n))
def boom(): u=np.arange(int(.5*sr))/sr; return np.sin(2*np.pi*(45*u+4*(1-np.exp(-u*22))))*np.exp(-u*8)
for k in range(6): put(click(1800+200*(k%2)),.4+k*.1,.10+.02*k)
put(whoosh(.7),.85,.30); put(boom(),2.0,.55); put(click(900,.06),2.0,.3)
for k in range(4): put(click(2300,.04),2.12+k*.1,.22)
for k in range(8): put(click(1500+250*k,.035),2.54+k*.07,.20)
put(whoosh(.4),3.08,.20); put(click(2600,.05),3.5,.5); put(boom(),3.5,.25)
put(whoosh(.35),4.95,.18); put(click(3000,.02),5.94,.35); put(click(4200,.05),6.0,.55); put(click(2400,.07),6.08,.45)
put(whoosh(.9,0),7.0,.25); put(whoosh(.8),8.0,.28); put(click(2000,.04),9.0,.6); put(boom(),9.0,.5)
put(click(2600,.03),9.5,.35); put(click(2600,.03),10.0,.35); put(whoosh(.6),10.8,.14); put(whoosh(.5),12.9,.2); put(boom(),13.1,.35); put(click(1600,.04),13.6,.25)
x=np.tanh(x*.95)*.9; print(np.abs(x).max())
with wave.open('a.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes())
