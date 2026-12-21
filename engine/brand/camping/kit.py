# ערכת מותג – מוצרים לקמפינג וטיולים (גרסה 1)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONTS = '/home/claude/brand/fonts/'
W, H = 1080, 1920
KIT = dict(
    night=(14, 31, 26),        # ירוק לילה של יער
    fire=(255, 138, 31),       # כתום מדורה – צבע מבטא
    sand=(242, 230, 208),      # חול – טקסט משני
    white=(255, 255, 255),
)
def font(name, size, weight):
    f = ImageFont.truetype(FONTS + name, size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes([weight]); return f
def head(size): return font('Rubik[wght].ttf', size, 900)
def body(size): return font('Heebo[wght].ttf', size, 700)

def text_rtl(d, xy_right, txt, f, fill, anchor='ra'):
    d.text(xy_right, txt, font=f, fill=fill, anchor=anchor, direction='rtl', language='he')

def shadow_text(img, xy, txt, f, fill, anchor='ma'):
    sh = Image.new('RGBA', img.size, (0,0,0,0)); sd = ImageDraw.Draw(sh)
    sd.text((xy[0]+4, xy[1]+6), txt, font=f, fill=(0,0,0,200), anchor=anchor, direction='rtl', language='he')
    sh = sh.filter(ImageFilter.GaussianBlur(8)); img.alpha_composite(sh)
    ImageDraw.Draw(img).text(xy, txt, font=f, fill=fill, anchor=anchor, direction='rtl', language='he')

def brand_tag(img):
    d = ImageDraw.Draw(img); f = body(34); t = 'מוצרים לקמפינג וטיולים'
    w = d.textlength(t, font=f, direction='rtl', language='he')
    x1, y1 = W-48, 70; x0 = x1 - w - 80
    d.rounded_rectangle([x0, y1, x1, y1+64], 32, fill=KIT['night']+(220,))
    d.ellipse([x1-50, y1+22, x1-30, y1+42], fill=KIT['fire'])
    text_rtl(d, (x1-64, y1+32), t, f, KIT['sand'], anchor='rm')

def progress(img, frac):
    d = ImageDraw.Draw(img); d.rectangle([0,0,W,10], fill=(255,255,255,60)); d.rectangle([W-int(W*frac),0,W,10], fill=KIT['fire'])

def headline(img, line1, line2, y):
    shadow_text(img, (W//2, y), line1, head(92), KIT['white'])
    shadow_text(img, (W//2, y+112), line2, head(92), KIT['fire'])

def caption(img, txt, y):
    d = ImageDraw.Draw(img); f = body(52)
    w = d.textlength(txt, font=f, direction='rtl', language='he')
    d.rounded_rectangle([W/2-w/2-36, y, W/2+w/2+36, y+92], 22, fill=KIT['night']+(225,))
    d.rectangle([W/2+w/2+36-10, y+18, W/2+w/2+36-4, y+74], fill=KIT['fire'])
    d.text((W/2, y+46), txt, font=f, fill=KIT['white'], anchor='mm', direction='rtl', language='he')

def layout_full(frame, cx):
    """פריסה א: חיתוך אנכי מלא. cx = מרכז החיתוך בפיקסלים של המקור"""
    fw, fh = frame.size; cw = int(fh*9/16); x0 = max(0, min(fw-cw, cx-cw//2))
    img = frame.crop((x0, 0, x0+cw, fh)).resize((W, H), Image.LANCZOS).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0,0,0,0)); gd = ImageDraw.Draw(g)
    for i in range(520): gd.line([(0,i),(W,i)], fill=(0,0,0,int(150*(1-i/520))))
    for i in range(560): gd.line([(0,H-i),(W,H-i)], fill=(0,0,0,int(170*(1-i/560))))
    img.alpha_composite(g); return img, 300, 1560

def layout_frame(frame):
    """פריסה ב: הסרטון ברוחב מלא במרכז, רקע מטושטש, טקסט מעל ומתחת"""
    bg = frame.resize((int(H*16/9), H)).crop((int(H*16/9)//2-W//2, 0, int(H*16/9)//2+W//2, H))
    bg = bg.filter(ImageFilter.GaussianBlur(40)).convert('RGBA')
    bg.alpha_composite(Image.new('RGBA', (W, H), KIT['night']+(170,)))
    vh = int(W*frame.size[1]/frame.size[0]); y = 700
    v = frame.resize((W, vh), Image.LANCZOS).convert('RGBA'); bg.alpha_composite(v, (0, y))
    d = ImageDraw.Draw(bg); d.rectangle([0, y-6, W, y], fill=KIT['fire']); d.rectangle([0, y+vh, W, y+vh+6], fill=KIT['fire'])
    return bg, 330, y+vh+120
