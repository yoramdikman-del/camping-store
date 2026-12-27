import subprocess,numpy as np
SR=44100
def pcm(f): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-']),np.float32).reshape(-1,2).copy()
END='/home/claude/work/saddle-bike-tt.mp4'
D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',END]));E0=D-8.5
for src,cut,out in(('../bk/pedals.mp4',14.0,'rockbros-pedals-bike-tt.mp4'),('../bk/lights.mp4',14.7,'rockbros-lights-bike-tt.mp4')):
    a=pcm(src);e=pcm(END);n=int(cut*SR);x=int(.35*SR);fr=np.linspace(0,1,x)[:,None]
    en=np.abs(a[int((cut-1.5)*SR):int((cut+1.5)*SR)]).max(1).reshape(-1,SR//10).max(1) if True else 0;print(out,[round(float(v),2) for v in en])
    s0=int(E0*SR);tail=e[s0-x:].copy();g=np.sqrt((a[:n]**2).mean())/np.sqrt((e**2).mean());tail=tail*g
    m=np.concatenate([a[:n-x],a[n-x:n]*(1-fr)+tail[:x]*fr,tail[x:]]);m.astype(np.float32).tofile('a.raw')
    subprocess.run(['ffmpeg','-v','error','-y','-t',str(cut),'-i',src,'-ss',str(E0),'-i',END,'-f','f32le','-ar',str(SR),'-ac','2','-i','a.raw','-filter_complex','[0:v]scale=1080:1920,fps=30,setsar=1,format=yuv420p[p];[1:v]fps=30,setsar=1,format=yuv420p[q];[p][q]concat=n=2:v=1[v]','-map','[v]','-map','2:a','-c:v','libx264','-crf','19','-preset','veryfast','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True)
