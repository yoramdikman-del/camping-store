# קרוסלת מוצרים ממוספרת לכל חנות. שימוש: python3 build_multi_cards.py <תיקיית פלט>
import sys,subprocess,os
sys.path.insert(0,'/home/claude/camping-store/engine/brand/camping')
from kit import head,body
from PIL import Image,ImageDraw
R='/home/claude/work/rp_%s/media/%s/';S=1080;H=790
TH={'bike-store':((18,20,22),(198,255,0)),'photo-store':((30,41,69),(245,190,50)),'camping-store':((14,30,26),(255,138,30))}
def src(store,pid,spec):
    d=R%(store,pid)
    if spec[0]=='v':
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(spec[1]),'-i',d+'video.mp4','-frames:v','1','/tmp/f.png'],check=True)
        im=Image.open('/tmp/f.png').convert('RGB');box=spec[2]
    else:
        im=Image.open(d+f'img_0{spec[1]}.jpg').convert('RGB');box=spec[2]
    w,h=im.size;x0,y0,x1=box  # שברים; הגובה נגזר מהיחס
    X0,X1=x0*w,x1*w;Y0=y0*h;Y1=Y0+(X1-X0)*H/S
    assert Y1<=h+1,(pid,Y1,h)
    return im.crop((int(X0),int(Y0),int(X1),int(min(h,Y1)))).resize((S,H),Image.LANCZOS)
def card(store,n,pid,spec,title,sub,out):
    night,acc=TH[store];c=Image.new('RGB',(S,S),night);c.paste(src(store,pid,spec),(0,0));d=ImageDraw.Draw(c)
    d.rectangle([0,H,S,H+8],fill=acc)
    f=head(74)
    while d.textlength(title,font=f,direction='rtl',language='he')>S-260:f=head(f.size-2)
    g=body(42)
    while d.textlength(sub,font=g,direction='rtl',language='he')>S-260:g=body(g.size-1)
    d.text((S-55,H+50),title,font=f,fill='white',anchor='ra',direction='rtl',language='he')
    d.text((S-55,H+165),sub,font=g,fill=acc,anchor='ra',direction='rtl',language='he')
    d.ellipse([44,H+75,164,H+195],fill=acc);d.text((104,H+136),str(n),font=head(72),fill=night,anchor='mm')
    c.save(f'{out}/{store[:4]}-{n}.jpg',quality=93)
C={'bike-store':[
 ('1005011596788538',('i',5,(0,.25,1)),'הכול במקום אחד','תיק אוכף קטן, WEST BIKING'),
 ('1005008561994201',('i',3,(0,.13,1)),'פנצ\'ר? מתקנים וממשיכים','טלאים לפנימית בלי דבק, ROCKBROS'),
 ('1005007942092189',('i',3,(0,.17,1)),'בורג השתחרר באמצע','כלי כיס 16 ב-1, ROCKBROS'),
 ('1005007099789216',('i',1,(0,.25,.57)),'אוויר בלחיצת כפתור','משאבה חשמלית, CYCPLUS'),
 ('1005007628477562',('i',1,(0,.2,1)),'התעכבתם, וכבר חושך','פנס קדמי נטען, ROCKBROS')],
'photo-store':[
 ('1005006934021585',('v',17,(.29,.07,1)),'הכול על הכתף','תיק צד 10 ליטר, K&F'),
 ('1005007435611423',('i',3,(0,.2,1)),'סוללה? כרטיס? יודעים איפה','פאוץ\' לציוד קטן, PGYTECH'),
 ('1005006574202853',('i',4,(0,.09,.92)),'אבק על העדשה? לא נוגעים','משפך אוויר, JJC'),
 ('1005002218348425',('i',5,(0,.05,1)),'פחות השתקפויות במים','פילטר מקטב, K&F'),
 ('4000614369745',('i',4,(0,.21,1)),'גם מי שמצלם בתמונה','חצובה גמישה, Ulanzi')],
'camping-store':[
 ('1005005191724799',('v',20.3,(0,.08,1)),'להבה בכמה שניות','גזייה מתקפלת, WIDESEA'),
 ('1005005179105161',('i',1,(0,.19,1)),'מים לכולם, בבת אחת','קומקום שטח, WIDESEA'),
 ('1005007989133428',('i',4,(0,.2,1)),'כוס קלה, בלי לעטוף במגבת','ספל טיטניום, Tiartisan'),
 ('1005005269300141',('i',6,(0,.25,1)),'יושבים, גם כשהאדמה רטובה','מושב מתקפל, WIDESEA'),
 ('1005006782010244',('i',6,(0,.2,1)),'וכוס שנייה בדרך חזרה','תרמוס נירוסטה, UPORS')]}
out=sys.argv[1]
for s,L in C.items():
    sh=Image.new('RGB',(5*440,440),'white')
    for n,(p,sp,t,u) in enumerate(L,1):
        card(s,n,p,sp,t,u,out);sh.paste(Image.open(f'{out}/{s[:4]}-{n}.jpg').resize((430,430)),((n-1)*440,5))
    sh.save(f'{out}/sheet_{s[:4]}.jpg')
