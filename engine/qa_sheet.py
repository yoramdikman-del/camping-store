# דף בדיקה: פריים בתחילת ובסוף כל קטע בסרטון המוגמר
import json, sys, subprocess
spec = json.load(open(sys.argv[1])); out = spec['out']; WD = spec['workdir']
durs = [(s['t'][1]-s['t'][0])/s.get('speed',1.0) for s in spec['segments']] + [spec.get('cta_dur',3.0), spec.get('follow_dur',3.0)]
t0 = 0; files = []
for i, d in enumerate(durs):
    for j, t in enumerate((t0+0.12, t0+d-0.12)):
        f = f'{WD}/q{i}_{j}.jpg'; subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',out,'-frames:v','1','-vf','scale=160:-1',f], check=True); files.append(f)
    t0 += d
from PIL import Image
ims=[Image.open(f) for f in files]; w,h=ims[0].size; cols=len(ims)//2
s=Image.new('RGB',(w*cols,h*2))
for i,im in enumerate(ims): s.paste(im,((i//2)*w,(i%2)*h))
s.save(f'{WD}/qa.jpg'); print(f'{WD}/qa.jpg')
