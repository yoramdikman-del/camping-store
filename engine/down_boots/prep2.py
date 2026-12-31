from PIL import Image,ImageFilter
import numpy as np,math,skia
rng=np.random.default_rng(4)
def tuft(n,S=512):
    su=skia.Surface(S,S); g=su.getCanvas(); g.clear(0)
    def ln(x0,y0,x1,y1,w,v,a):
        g.drawLine(x0,y0,x1,y1,skia.Paint(AntiAlias=True,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,Style=skia.Paint.kStroke_Style,Color4f=skia.Color4f(v,v,v,a)))
    C=[(S/2+rng.normal(0,S*.075),S/2+rng.normal(0,S*.06)) for _ in range(5)]
    for i in range(n):
        an=rng.uniform(0,2*math.pi); L=S*.4*rng.beta(2.2,2); st=22; c=C[rng.integers(5)]; X=c[0]+rng.normal(0,S*.025); Y=c[1]+rng.normal(0,S*.025); cu=rng.normal(0,.11); wv=rng.uniform(.03,.13)
        for j in range(st):
            f=j/st; an+=cu*.5+rng.normal(0,wv); nx=X+math.cos(an)*L/st; ny=Y+math.sin(an)*L/st
            ln(X,Y,nx,ny,1.5*(1-f)+.45,rng.uniform(.86,1),.62*(1-f)**1.1+.06)
            if j>3 and rng.random()<.5:
                b=an+rng.choice([-1,1])*rng.uniform(.6,1.2); l=S*.022*(1-f)+3; ln(nx,ny,nx+math.cos(b)*l,ny+math.sin(b)*l,.5,1,.32*(1-f))
            X,Y=nx,ny
    A=su.toarray().astype(float); al=A[...,3]/255
    yy,xx=np.mgrid[:S,:S]; r=np.hypot(yy-S/2,xx-S/2)/S; core=np.exp(-(r/.12)**2)*.75; al=1-(1-al)*(1-core)
    L=np.clip(.80+.20*np.clip(1-(yy/S-.25),0,1)+.1*A[...,3]/255,0,1)*255
    return Image.fromarray(np.dstack([L*.985,L*.992,L,al*255]).clip(0,255).astype('uint8'))
T=[tuft(n) for n in(520,380,620,300)]
at=Image.new('RGBA',(2048,1024))
for i,t in enumerate(T): at.paste(t,(i*512,0)); at.paste(t.filter(ImageFilter.GaussianBlur(26)),(i*512,512))
at.save('tufts.png')
d=np.array(Image.open('down.jpg').convert('RGB'))[205:470,515:995].astype(float); L=d.mean(2); al=np.clip((L-60)/120,0,1)
yy=np.linspace(0,1,d.shape[0])[:,None]; al[:110,:62]=0; g=L.clip(150,255); d=np.dstack([g*.985,g*.99,g]); al=al*np.clip((1-yy)/.35,0,1); Image.fromarray(np.dstack([d,al*255]).astype('uint8')).resize((1440,795),Image.LANCZOS).save('pile.png')
Image.open('foot.webp').convert('RGB').crop((0,20,636,175)).resize((1600,390),Image.LANCZOS).save('mount.jpg',quality=92)
Image.open('view.jpg').convert('RGB').crop((95,243,790,1313)).resize((1390,2140),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2)).save('v1.jpg',quality=93)
Image.open('tent.jpg').convert('RGB').crop((97,284,694,1008)).resize((1791,2172),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2)).save('v2.jpg',quality=93)
q=Image.new('RGB',(1500,900),(70,100,150)); y=Image.open('boots.png'); y.thumbnail((740,700)); q.paste(y,(0,0),y); y=T[0].copy(); q.paste(y,(760,0),y); y=Image.open('pile.png').resize((600,330)); q.paste(y,(800,540),y); m=Image.open('mount.jpg').resize((700,170)); q.paste(m,(0,710)); q.save('q.jpg')
# שכבות יד ושקית
p=np.array(Image.open('pouch.png')); al=p[...,3]; print([ (r,int(np.where(al[r]>60)[0].min()),int(np.where(al[r]>60)[0].max())) for r in range(60,760,60) if (al[r]>60).any()])
