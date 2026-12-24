import sys,subprocess
sys.path.insert(0,'/home/claude/camping-store/engine/brand/camping')
import kit
from kit import *
from PIL import Image,ImageDraw
V='/home/claude/vids/';S=1080
def fr(v,t,box=None):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',V+v,'-frames:v','1','car/f.png'],check=True)
    im=Image.open('car/f.png').convert('RGB');return im.crop(box) if box else im
def card(im,title,sub,name):
    num=name
    # תמונה 1080x790 למעלה, פס טקסט למטה
    h=790;r=S/h;w0,h0=im.size
    if w0/h0>r: w=int(h0*r);x=(w0-w)//2;im=im.crop((x,0,x+w,h0))
    else: hh=int(w0/r);y=(h0-hh)//2;im=im.crop((0,y,w0,y+hh))
    c=Image.new('RGBA',(S,S),KIT['night']+(255,));c.paste(im.resize((S,h),Image.LANCZOS),(0,0))
    d=ImageDraw.Draw(c);d.rectangle([0,h,S,h+8],fill=KIT['fire'])
    f=head(74)
    while d.textlength(title,font=f,direction='rtl',language='he')>S-260: f=head(f.size-3)
    d.text((S-55,h+50),title,font=f,fill=KIT['white'],anchor='ra',direction='rtl',language='he')
    d.text((S-55,h+165),sub,font=body(42),fill=KIT['fire'],anchor='ra',direction='rtl',language='he')
    d.ellipse([44,h+75,164,h+195],fill=KIT['fire']);d.text((104,h+136),num,font=head(72),fill=KIT['night'],anchor='mm')
    c.convert('RGB').save(f'car/{name}.jpg',quality=93)
card(fr('cabinbag.mp4',22.3,(0,200,720,740)),'המזוודה לא הגיעה? זה איתך','תיק לעלייה למטוס, FLCC','1')
A=Image.open('/mnt/user-data/uploads/8c2d2a77-image.png').convert('RGB').crop((812,560,1356,1010))
card(A,'תמיכה לצוואר, גם בטיסה','כרית צוואר לטיסה','2')
def pad(im):
    from PIL import ImageFilter as F
    w=int(im.height*1080/790);bg=im.resize((w,int(w*im.height/im.width))).crop((0,200,w,200+im.height)).filter(F.GaussianBlur(45));bg=Image.blend(bg,Image.new('RGB',bg.size,KIT['night']),.35);bg.paste(im,((w-im.width)//2,0));return bg
card(pad(fr('cubes.mp4',7.7,(0,330,1280,1790))),'המזוודה נסגרת','קוביות אריזה עם דחיסה, BAGSMART','3')
card(fr('bag1.mp4',40.6,(130,0,1210,720)),'שלושה ימים, תיק אחד','תיק גב שנפתח שטוח, BANGE','4')
card(fr('bag2.mp4',35.9,(120,0,1080,720)),'סוף שבוע, תיק קל','תיק נסיעות מרופד, BAGSMART','5')
sh=Image.new('RGB',(5*440,440));[sh.paste(Image.open(f'car/{i+1}.jpg').resize((430,430)),(i*440,5)) for i in range(5)];sh.save('car/sheet.jpg')
