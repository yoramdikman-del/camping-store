import numpy as np
from scipy.signal import butter,sosfilt,lfilter
sr=44100
f=lambda m:440*2**((m-69)/12)
def ks(m,d,bright=.55,rng=None):           # מיתר פרוט
    n=int(d*sr); p=sr/f(m); P=int(p); b=rng.uniform(-1,1,P); b=lfilter([1-bright+.3],[1,-(bright-.3)],b) if 0 else np.convolve(np.r_[b,b[:4]],[.25,.5,.25],'valid')[:P]
    x=np.zeros(n); x[:min(P,n)]=b[:min(P,n)]
    a=np.zeros(P+2); a[0]=1; a[P]=-.5*.996; a[P+1]=-.5*.996
    y=lfilter([1],a,x); return y/(np.abs(y).max()+1e-9)
def lp(x,c,o=2): return sosfilt(butter(o,c,'low',fs=sr,output='sos'),x)
def hpf(x,c,o=2): return sosfilt(butter(o,c,'high',fs=sr,output='sos'),x)
KEYS={'min':[(0,3,7,10),(5,8,12,15),(8,12,15,19),(7,10,14,17)],'maj':[(0,4,7,11),(9,12,16,19),(5,9,12,16),(7,11,14,17)],'dor':[(0,3,7,10),(5,9,12,15),(0,3,7,10),(10,14,17,21)]}
def groove(total,bpm,seed,root=45,mode='dor',feel='funk',start=0,swing=.12,drums_from=0,fade=.6):
    R=np.random.default_rng(seed); n=int((total+1)*sr); L=np.zeros((n,2)); bt=60/bpm; st=bt/4
    def add(x,t,g=1,pan=0):
        s=int(t*sr); 
        if s>=n or s<0: return
        x=x[:n-s]*g; L[s:s+len(x),0]+=x*np.sqrt((1-pan)/2)*1.4; L[s:s+len(x),1]+=x*np.sqrt((1+pan)/2)*1.4
    T=lambda bar,q:start+bar*4*bt+q*st+(swing*st if q%2 else 0)+R.normal(0,.003)
    x=np.arange(int(.32*sr))/sr; kick=np.tanh(1.6*np.sin(2*np.pi*(46*x+6.5*(1-np.exp(-x*32)))))*np.exp(-x*11)
    x2=np.arange(int(.2*sr))/sr; sn=(hpf(R.standard_normal(len(x2)),1200)*np.exp(-x2*24)*.6+np.sin(2*np.pi*190*x2)*np.exp(-x2*30)*.6)
    clap=sum(np.roll(hpf(R.standard_normal(len(x2)),900)*np.exp(-x2*38),int(k*.009*sr)) for k in range(3))*.33
    hat=lambda d:hpf(R.standard_normal(int(.09*sr)),7000)*np.exp(-np.arange(int(.09*sr))/sr*d)
    shk=lambda:hpf(R.standard_normal(int(.07*sr)),5000)*np.sin(np.pi*np.linspace(0,1,int(.07*sr)))**2
    ch=KEYS[mode]; bars=int(np.ceil(total/(4*bt)))+1
    gp={'funk':[0,3,6,7,10,12,14],'folk':[0,2,4,6,8,10,12,14],'reggae':[2,6,10,14]}[feel]
    bp={'funk':[(0,0),(3,0),(6,12),(8,0),(11,7),(14,10)],'folk':[(0,0),(6,7),(8,0),(14,7)],'reggae':[(0,0),(3,0),(6,7),(10,7),(12,3)]}[feel]
    kp={'funk':[0,6,10],'folk':[0,8,10],'reggae':[8]}[feel]
    for b in range(bars):
        c=ch[b%4]; r=root+c[0]
        for q in gp:
            up=q%4==2; notes=c[1:] if feel!='folk' else [c[(q//2)%4],c[(q//2+2)%4]]
            for j,m in enumerate(notes if not up else notes[::-1]):
                y=ks(root+12+m,.9 if feel=='folk' else .16 if q in(3,7,14,2,6,10) else .32,rng=R); y=y*np.minimum(1,(len(y)-np.arange(len(y)))/(.03*sr)); add(hpf(y,180),T(b,q)+j*.009,.105*(1 if q%4==0 else .8),-.35 if j%2 else .3)
        for q,iv in bp:
            d=st*(2.4 if q%8==0 else 1.5); y=ks(r-12+iv if r>40 else r+iv,d,rng=R); k=np.arange(len(y))/sr; y=lp(y,700)+.7*np.sin(2*np.pi*f(r-12+iv if r>40 else r+iv)*k)*np.exp(-k*5); y*=np.minimum(1,(len(y)-np.arange(len(y)))/(.02*sr)); add(y,T(b,q),.3)
        x=np.arange(int(4*bt*sr))/sr; trem=1+.18*np.sin(2*np.pi*4.6*x)   # אורגן/רודס חם
        for j,m in enumerate(c): y=(np.sin(2*np.pi*f(root+12+m)*x+1.1*np.exp(-x*2)*np.sin(2*np.pi*f(root+12+m)*x))*trem)*np.minimum(x/.03,1)*np.exp(-x*.9)*np.minimum(1,(4*bt-x)/.05); add(y,start+b*4*bt,.045,(-.5,.2,.5,-.2)[j])
        if start+b*4*bt+.01>=drums_from:
            for q in kp: add(kick,T(b,q),.62)
            for q in(4,12): add(sn,T(b,q),.30); add(clap,T(b,q),.22,.1)
            for q in range(16):
                if q%2==0: add(hat(60 if q%4 else 95),T(b,q),.10 if q%4==2 else .06,.3)
                else: add(shk(),T(b,q),.05,-.4)
            if b%4==3: 
                for q in(13,14,15): add(sn,T(b,q),.12+.04*(q-13))
    L=L[:int(total*sr)]; w=np.zeros_like(L)          # חלל קצר
    for d,g in((.029,.16),(.047,.12),(.083,.08)): k=int(d*sr); w[k:]+=lp(L[:-k,::-1].T,4500).T*g
    L=np.tanh((L+w)*1.1); k=int(fade*sr); L[-k:]*=np.linspace(1,0,k)[:,None]**1.3
    return L
def rms(x): y=np.abs(x).max(1); y=x[y>.02]; return np.sqrt((y**2).mean())
