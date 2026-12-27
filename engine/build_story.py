import glob,importlib.util
from PIL import Image,ImageDraw
R='/home/claude/yoramdikman-del/'
def find(store,suf,n):
    pat=f'camp/*{suf}_img_0{n}.jpg' if store=='camping' else f'{R}{store}-store/media/*{suf}/img_0{n}.jpg'
    g=glob.glob(pat); assert len(g)==1,(pat,g); return Image.open(g[0]).convert('RGB')
def rnd(im,w,h,box=None,r=34):
    if box: W,H=im.size; im=im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    s=max(w/im.width,h/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    x=(im.width-w)//2;y=(im.height-h)//2; im=im.crop((x,y,x+w,y+h))
    m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle([0,0,w*2-1,h*2-1],r*2,fill=255);return im,m.resize((w,h))
J={'bike':('מה חסר לכם ברכיבה?',('120507',4,(0,.2,1,.8)),[('575491',1),('526003',1),('092189',1),('340760',1),('477562',1),('120507'and'813213' if 0 else '312199',1)],(32,42,38)),
'photo':('מה חסר לכם בתיק הצילום?',('611423',3,(0,.2,1,.8)),[('202853',1),('923941',4),('277930',1),('369745',4,(.1,.25,.85,1)),('470998',3,(.48,.4,1,.95)),('657329',1,(.06,.17,.94,.78))],(31,43,78)),
'camping':('מה חסר לכם לטיול הבא?',('133428',1,(0,.2,1,.8)),[('508703',1,(0,0,1,.6)),('801852',1),('758153',1),('109795',1),('736041',1),('249052',1)],(24,54,44))}
for k,(t,hero,tiles,bg) in J.items():
    sp=importlib.util.spec_from_file_location(k,f'/home/claude/brand/{k}/kit.py');kit=importlib.util.module_from_spec(sp);sp.loader.exec_module(kit)
    im=Image.new('RGBA',(1080,1920),bg+(255,))
    kit.shadow_text(im,(540,205),t,kit.head(76),(255,255,255))
    kit.shadow_text(im,(540,308),'רק מה שעבר את הסינון שלנו · קישורי שותפים',kit.body(36),kit.KIT['fire'])
    def put(a,x,y,w,h):
        p=find(k,a[0],a[1]);c,m=rnd(p,w,h,a[2] if len(a)>2 else None);im.paste(c,(x,y),m)
    put(hero,80,385,920,540)
    for i,a in enumerate(tiles): put(a,80+(2-i%3)*312,943+(i//3)*314,296,296)
    im.convert('RGB').save(f'story-{k}.png')
