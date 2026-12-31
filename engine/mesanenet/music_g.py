import numpy as np,subprocess,re,json,os,io
from scipy.io import wavfile
from scipy.signal import resample_poly,fftconvolve,butter,sosfilt
sr=44100;V='/home/claude/filter/vsco';F=open('/tmp/q/vs.txt').read().split('\n');N=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def load(p):
    q='/home/claude/filter/smp/'+p.replace('/','__')
    if not os.path.exists(q):
        os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(subprocess.run(['git','-C',V,'show','HEAD:'+p],stdout=-1,check=True).stdout)
    r=subprocess.run(['ffmpeg','-v','error','-i',q,'-ac','2','-ar',str(sr),'-f','f32le','-'],stdout=-1).stdout
    x=np.frombuffer(r,np.float32).reshape(-1,2).astype(float);m=np.abs(x).max(1);i=np.argmax(m>m.max()*.04);return x[max(0,i-60):]
def f0(x):
    y=x[int(.05*sr):int(.05*sr)+16384].mean(1);y=y-y.mean();y=y*np.hanning(len(y));a=np.fft.irfft(np.abs(np.fft.rfft(y,65536))**2)[:4000];lo=int(sr/1500);k=lo+np.argmax(a[lo:2000]);
    for d in(2,3,4):
        j=round(k/d)
        if j>lo and a[max(lo,j-3):j+4].max()>.88*a[k]: k=j
    return sr/k
class I:
    def __init__(s,pre,vel,inc=''):
        P=[p for p in F if p.lower().startswith(pre.lower()) and p.endswith('.wav') and re.search(vel,p) and inc in p];s.d={}
        for p in P:
            m=re.search(r'_([A-G])(#?)(-?\d)_',p) or re.search(r'_([A-G])(#?)(-?\d)',p)
            if m: s.d.setdefault(N[m[1]]+(m[2]=='#')+12*(int(m[3])+1),[]).append(p)
        assert s.d,pre
        ks=sorted(s.d);k=ks[len(ks)//2];o=[]
        for k in ks[len(ks)//3:len(ks)//3+4]:
            m=69+12*np.log2(f0(load(s.d[k][0]))/440);o.append(round((m-k)/12))
        s.o=12*int(np.median(o));s.c={};s.n=0;print(pre,len(P),ks[0]+s.o,ks[-1]+s.o,o)
    def note(s,m,dur=None):
        k=min(s.d,key=lambda q:abs(q+s.o-m));s.n+=1;p=s.d[k][s.n%len(s.d[k])];c=(p,m)
        if c not in s.c:
            x=load(p)[:int(2.2*sr)];r=2**((m-k-s.o)/12);t=np.arange(0,len(x)-1,r);x=np.stack([np.interp(t,np.arange(len(x)),x[:,j]) for j in(0,1)],1);s.c[c]=x/np.sqrt((x[:int(.12*sr)]**2).mean()+1e-9)*.1
        x=s.c[c]
        if dur: n=int((dur+.07)*sr);x=x[:n].copy();e=int(.06*sr);x[-e:]*=np.linspace(1,0,min(e,len(x)))[:,None]
        return x
def one(p): x=load(p);return x/np.abs(x).max()
# --- קצב
def seg(a,b,n,t): 
    o=[]
    for i in range(n): o.append(t);t+=60/(a+(b-a)*i/n)
    return o,t
IN,T=seg(166,172,12,0.);B=[]
for a,b,n in((172,186,16),(186,214,16),(214,252,16)): o,T=seg(a,b,n,T);B+=o
REV=T; CTA=REV+1.62; o,T=seg(222,222,12,CTA); B2=o; FIN=T; END=FIN+1.25
json.dump(dict(IN=IN,B=B,REV=REV,CTA=CTA,B2=B2,FIN=FIN,END=END),open('/home/claude/filter/beats.json','w')); print('rev',REV,'cta',CTA,'end',END)
MEL=[(0,1),(2,1),(3,1),(5,1),(7,1),(3,1),(7,2),(6,1),(2,1),(6,2),(5,1),(1,1),(5,2),(0,1),(2,1),(3,1),(5,1),(7,1),(3,1),(7,1),(12,1),(10,1),(7,1),(3,1),(7,1),(10,4)]
M2=[(0,1),(2,1),(4,1),(5,1),(7,1),(4,1),(7,2),(8,1),(4,1),(8,2),(7,1),(4,1),(7,2),(0,1),(2,1),(4,1),(5,1),(7,1),(4,1),(7,2),(8,1),(4,1),(8,2),(7,4)]
if __name__=='__main__':
    X=np.zeros((int((END+.6)*sr),2));D=X.copy()
    def put(x,t,v,pan=0,dry=False):
        i=int(t*sr);x=x[:max(0,len(X)-i)];g=np.array([1-max(0,pan),1+min(0,pan)])*v;(D if dry else X)[i:i+len(x)]+=x*g
    names=lambda k:[p for p in F if re.search(k,p,re.I)]
    CP=I('Strings/Cello Section/pizz','v2');CS=I('Strings/Cello Section/spic','v2')
    vd=sorted({'/'.join(p.split('/')[:-1]) for p in F if re.match(r'Strings/Violin Section.*',p,re.I)});print(vd)
    VP=I([d for d in vd if re.search('piz',d,re.I)][0],'.');VS=I([d for d in vd if re.search('spic|stac',d,re.I)][0],'.')
    BN=I('Woodwinds/Bassoon/stac','v2');TP=I('Brass/Trumpet/stac','v3');TB=I('Brass/Tenor Trombone/stac','v3');TU=I('Brass/Tuba/stac','v2');HN=I('Brass/F Horn/stac','v2|v3')
    tim=[I2 for I2 in [one('Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav'),one('Percussion/Timpani/Timpani3_Hit_v4_rr1_Sum.wav')]]
    bd=one(names(r'^Percussion/BDrumNewhit_v6_rr1')[0]);cr=one('Percussion/cymbal-crash1_ff_rr1.wav');cm=one('Percussion/cymbal-crash1_mf_rr1.wav')
    def mel(M,bt,root,parts):
        g=lambda e:np.interp(e/2,np.arange(len(bt)+1),bt+[2*bt[-1]-bt[-2]]);e=0
        for s,l in M:
            t=g(e);d=(g(e+l)-t)
            for ins,o,v,pan in parts: put(ins.note(root+s+o,d*.95),t+np.random.default_rng(int(e*7+o+99)).uniform(0,.006),v*(1.12 if e%8==0 else 1),pan)
            e+=l
    def off(bt,ch,ins,v,pan=0,bass=None,bv=0):
        b=bt+[2*bt[-1]-bt[-2]]
        for i in range(len(bt)):
            if bass and i%2==0: put(bass.note(ch[0]-12+(7 if i%4==2 else 0),.25),b[i],bv)
            if i%2==1:
                for c in ch[1:]: put(ins.note(c,.16),b[i],v,pan)
    off(IN,[47,54,59],CP,.20,.3,CP,.75)
    for i,b in enumerate(IN):
        if i%4==0: put(tim[0],b,.10)
    mel(MEL,B[:16],47,[(CP,0,.95,.15),(CP,-12,.5,.2),(BN,0,.42,-.25)]); off(B[:16],[47,54,59],CP,.16,.3)
    mel(M2,B[16:32],54,[(VP,12,.62,-.35),(CP,0,.8,.2),(BN,0,.45,-.2),(CS,0,.3,.1)]); off(B[16:32],[42,58,61,66],HN,.17,.35,CP,.5)
    mel(MEL,B[32:48],59,[(VS,12,.75,-.4),(VS,0,.6,-.3),(CS,-12,.7,.3),(TP,0,.34,.1),(TB,-12,.34,.25)]); off(B[32:48],[47,59,62,66],HN,.26,.3,TU,.55)
    for i,b in enumerate(B): 
        k=i/48
        if i>=16 and i%2==0: put(bd,b,.10+.35*max(0,k-.3),0)
        if i>=32: put(tim[i%2],b,.12+.25*(i-32)/16,.1)
        if i>=40: put(cm,b,.05+.012*(i-40),.2)
    def tutti(t,ch,v,d=.5):
        for ins,ns in((TP,ch[-2:]),(TB,ch[1:3]),(HN,ch[1:]),(TU,[ch[0]-12]),(VS,[c+12 for c in ch[1:]]),(CS,ch[:2])):
            for c in ns: put(ins.note(c,d),t,v*.42)
        put(bd,t,.75*v);put(tim[0],t,.6*v)
    tutti(REV,[47,59,62,66,71],1.15,.7);put(cr,REV,.55)
    q=(CTA-REV)/4
    tutti(REV+q*2.5,[42,58,61,66],.8,.18);tutti(REV+q*3.25,[42,58,61,66],.95,.18)
    mel(MEL[:13]+MEL[21:],B2,59,[(VS,12,.85,-.4),(VS,0,.7,-.3),(CS,-12,.8,.3),(TP,0,.5,.1),(TP,12,.22,-.1),(TB,-12,.5,.25)]);off(B2,[47,59,62,66],HN,.32,.3,TU,.65);put(cr,CTA,.42)
    for i,b in enumerate(B2): put(bd,b,.45 if i%2==0 else .16);put(cm,b,.10 if i%2 else .04,.2);put(tim[i%2],b,.32)
    tutti(FIN,[47,59,62,66,71],1.2,.8);put(cr,FIN,.6)
    # אולם
    rng=np.random.default_rng(1);n=int(1.5*sr);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/sr*4.6)[:,None];ir[:int(.012*sr)]=0
    ir=sosfilt(butter(2,[250,5200],'band',fs=sr,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(X[:,j],ir[:,j])[:len(X)] for j in(0,1)],1)
    Y=X+w*.30
    # אפקטים: נפילת פנסים (הקשה מתכתית קטנה) ונשיפה לפני החשיפה
    C=json.load(open('/home/claude/filter/cues_g.json')) if os.path.exists('/home/claude/filter/cues_g.json') else []
    for j,t in enumerate(C):
        k=int(.09*sr);u=np.arange(k)/sr;f=[1450,1830,2210,1640][j%4];z=(np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*2.76*u))*np.exp(-u*60);put(np.stack([z,z],1),t,.028,((j*37)%10-5)/9,True)
    zz=np.random.default_rng(8)
    for j,t in enumerate(C):
        if j%2==0:
            k=int(.42*sr);n_=zz.normal(0,1,k);n_=sosfilt(butter(2,[500,3600],'band',fs=sr,output='sos'),n_);u=np.linspace(0,1,k);n_*=u**2*(1-u)**.7;n_/=np.abs(n_).max();put(np.stack([n_,n_],1),t+.03,.05,((j*53)%10-5)/6,True)
    Y=Y[:int(END*sr)]+D[:int(END*sr)]
    env=np.interp(np.arange(len(Y))/sr,[0,B[16],B[32],REV,END-.35,END],[1.5,1.35,1.12,1.,1.,0]);Y*=env[:,None]
    Y=np.tanh(Y/np.percentile(np.abs(Y),99.7)*.95)*.9;wavfile.write('/home/claude/filter/mg.wav',sr,(Y*32767).astype(np.int16))
