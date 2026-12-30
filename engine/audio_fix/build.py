import json,os,subprocess,wave,zlib,numpy as np,sub
from music import groove,rms
sr=44100; os.makedirs('out',exist_ok=True); R=json.load(open('R.json')); done={}; rep=[]
def wav(p,x):
    with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
FE=[('funk','dor',45,104),('folk','maj',48,112),('reggae','min',45,92),('funk','min',43,110),('folk','dor',50,100),('funk','maj',46,116),('reggae','maj',48,96),('folk','min',45,108)]
for u,r in R.items():
    b=r['best'][0] if r['best'] else None
    if not b or b[0]<.5: continue
    h=subprocess.run(['ffmpeg','-v','error','-i',r['f'],'-map','0:v','-c','copy','-f','md5','-'],capture_output=True,text=True).stdout.strip()[-32:]
    name='w-'+b[1].replace('reel-','').replace('hot-','').replace('word-','').replace('-cta-','-')+'-'+h[:6]
    if h in done: r['new']=done[h]; continue
    a,off,n,pad,seg,o,vv,_=sub.analyse(r['f'],b[1],b[2]); y=a.copy()
    if '-cta-' in b[1]:                      # מסך סיום בלי מוזיקה: מוסיפים מוזיקה
        k=int(b[1][-2:])+(8 if 'camp' in b[1] else 0); fe,mo,ro,bp=FE[k%len(FE)]
        s=off-int(.1*sr); y[off:off+n]=o[pad:pad+n]; ln=len(y)-s; m=groove(ln/sr,bp,k+11,ro,mo,fe,fade=1.2)[:ln]; m=m*(.115/rms(m)); q=int(.08*sr); m[:q]*=np.linspace(0,1,q)[:,None]; y[s:s+len(m)]+=m; kind='outro '+fe
    else:
        g=np.ones(len(y)); e0,e1=off,off+n; w=int(.15*sr); g[e0:e1]=1/.3; k=np.ones(w)/w; g=np.convolve(np.pad(g,w//2,'edge'),k,'valid')[:len(y)]
        z=y.copy(); lo=off-pad; z[lo:lo+len(o)]=o[:len(z)-lo]; y=z*g[:,None]; kind='unduck'
    y=np.where(np.abs(y)>.8,np.sign(y)*(.8+.18*np.tanh((np.abs(y)-.8)/.18)),y)
    wav('t.wav',y); p=f'out/{name}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',r['f'],'-i','t.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',p],check=True)
    L=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-6)
    v2=sub.pcm(p).mean(1); vc=sub.pcm(sub.VS+b[1]+'.mp3').mean(1)[:n]; from_=np.diff(v2[off:off+n]); d=np.diff(vc)[:len(from_)]; c=float(from_@d/np.sqrt((from_@from_)*(d@d)))
    done[h]=r['new']=p; rep.append((name,kind,'seg %.0f'%L(y[off:off+n]),'before %.0f'%L(a[max(0,off-3*sr):off]),'after %.0f'%L(y[off+n:]) if len(y)-off-n>4000 else '','voice corr %.3f'%c,'peak %.2f'%np.abs(y).max()))
    print(*rep[-1],flush=True)
json.dump(R,open('R2.json','w'),ensure_ascii=False); print(len(done),sum(os.path.getsize(p) for p in done.values())/1e6,'MB')
