from rembg import remove,new_session
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
s=new_session('isnet-general-use')
def sv(a,n):
    b=a.getbbox();a=a.crop(b);k=420/max(a.size);a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS);a.save(f'c_{n}.png');print(n,a.size)
O=lambda i:Image.open(f'img/{i}.jpg').convert('RGB')
def crop(i,bx,n): sv(remove(O(i).crop(bx),session=s),n)
def ell(i,cx,cy,rx,ry,n,rot=0):
    im=O(i).crop((int(cx-rx*1.3),int(cy-ry*1.3),int(cx+rx*1.3),int(cy+ry*1.3))).convert('RGBA');k=4
    m=Image.new('L',(im.width*k,im.height*k));ImageDraw.Draw(m).ellipse([im.width*k*(.5-.5/1.3),im.height*k*(.5-.5/1.3),im.width*k*(.5+.5/1.3),im.height*k*(.5+.5/1.3)],fill=255)
    im.putalpha(m.resize(im.size,Image.LANCZOS).rotate(rot));sv(im,n)
ell('1005007822575491',410,436,66,68,'ring1'); ell('1005007966963944',398,374,74,76,'ring2')
crop('1005007635018664',(100,60,700,700),'hero'); crop('1005010288468134',(240,90,560,760),'coospo')
crop('1005008562336979',(400,300,820,1200),'bar'); crop('1005004671337695',(80,120,460,960),'magene')
crop('1005008202266052',(40,450,660,780),'blalion'); crop('1005007549613183',(200,400,560,680),'west')
crop('1005007821844814',(300,380,480,560),'trap')
for i,k in enumerate(('1005007628477562','1005009892823220','1005012924098336')): sv(Image.open(f'/home/claude/repos/bs/solutions/cut/{k}.webp').convert('RGBA'),f'front{i}')
import glob
F=sorted(glob.glob('c_*.png'));S=Image.new('RGB',(1500,900),(40,60,60))
for i,f in enumerate(F): m=Image.open(f);m.thumbnail((290,290));S.paste(m,(i%5*300,i//5*300),m);ImageDraw.Draw(S).text((i%5*300,i//5*300),f)
S.save('/tmp/q/c.jpg')
