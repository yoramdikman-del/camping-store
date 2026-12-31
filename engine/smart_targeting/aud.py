import numpy as np,subprocess,wave
sr=44100;T=18.2;N=int(T*sr);b=60/116
# פעימה נופלת על 5.30
p=.48762; k=round((147-p)/(b*4)); st=p+k*4*b; st=st-(5.30%(4*b))
m=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss {st:.4f} -t 18.4 -i /home/claude/voice-studio/music/yoram-disco-117.mp3 -ac 2 -ar 44100 -f f32le -',shell=True,stdout=-1).stdout,np.float32).reshape(-1,2)[:N].astype(float)
t=np.arange(N)/sr
F=np.fft.rfft(m,axis=0);fr=np.fft.rfftfreq(N,1/sr);lo=np.fft.irfft(F/(1+(fr/420)**4)[:,None],N,axis=0)
w=np.interp(t,[0,1.4,1.5,4.6,4.75,5.28,5.31,18.2],[1,1,0,0,.85,.85,0,0])[:,None]
x=(m*(1-w)+lo*w*1.3)*np.interp(t,[0,17.2,18.2],[1,1,0])[:,None]*.85
R=np.random.default_rng(3)
def put(y,a,g):
    s=int(a*sr); y=y[:max(0,N-s)]; x[s:s+len(y)]+=(y*g)[:,None]
def bp(n,c,w=.5): F=np.fft.rfft(R.standard_normal(n)); f=np.fft.rfftfreq(n,1/sr); y=np.fft.irfft(F*np.exp(-((np.log2(f+1)-np.log2(c))**2)/w),n); return y/np.abs(y).max()
def whoosh(d,up=1):
    n=int(d*sr); u=np.linspace(0,1,n); o=sum(bp(n,350*2**((j if up else 7-j)*.55),.25)*np.exp(-((u-(j+.5)/8)/.13)**2) for j in range(8)); return o/np.abs(o).max()
def click(c,d=.03): n=int(d*sr); return bp(n,c)*np.exp(-np.linspace(0,7,n))
def boom(): u=np.arange(int(.5*sr))/sr; return np.sin(2*np.pi*(45*u+4*(1-np.exp(-u*22))))*np.exp(-u*8)

for i in range(11): put(click(1700+260*(i%3)),.05+i*.09,.16)
put(click(900,.06),1.4,.5);put(whoosh(1.2),1.45,.34)
for i in range(6): put(click(700+120*i,.05),2.8+i*.11,.16)
put(whoosh(.5,0),4.2,.2);put(whoosh(.45),4.9,.26);put(boom(),5.3,.55);put(click(2400,.05),5.3,.3)
for c in (7.37,9.44): put(whoosh(.35),c-.2,.2);put(click(2600,.04),c,.3)
put(whoosh(1.0),11.5,.3);put(click(3000,.04),11.75,.35);put(click(3400,.04),12.0,.35);put(whoosh(.45),14.95,.24);put(boom(),15.36,.5)
x=np.tanh(x*1.25)*.9;print(np.abs(x).max(),st)
with wave.open('a.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes())
