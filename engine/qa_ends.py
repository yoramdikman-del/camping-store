# בקרת איכות: פריים ראשון ואחרון של כל קטע (מהקבצים עצמם, בלי סטייה בזמנים)
import sys, glob, subprocess, re
from PIL import Image
wd = sys.argv[1]; out = sys.argv[2]
segs = sorted(glob.glob(f'{wd}/seg*.mp4'), key=lambda p: int(re.findall(r'seg(\d+)', p)[0])) + [f'{wd}/cta.mp4']
cols = []
for p in segs:
    a = subprocess.run(['ffmpeg','-v','error','-ss','0.05','-i',p,'-frames:v','1','-vf','scale=110:-1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    b = subprocess.run(['ffmpeg','-v','error','-sseof','-0.04','-i',p,'-frames:v','1','-vf','scale=110:-1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    import io; cols.append((Image.open(io.BytesIO(a)), Image.open(io.BytesIO(b))))
w, h = cols[0][0].size; s = Image.new('RGB', (w*len(cols), h*2))
for i,(a,b) in enumerate(cols): s.paste(a,(i*w,0)); s.paste(b,(i*w,h))
s.save(out)
