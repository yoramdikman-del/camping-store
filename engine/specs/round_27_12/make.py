import json,subprocess,os,sys
S='/home/claude/src/';M='/home/claude/yoramdikman-del/photo-store/media/';G=M+'1005003416182958/';C=M+'1005002218348425/'
A='/home/claude/voice-studio/audio/'
# shot: (file, crop x,y,size as fractions of width or video start, dur, motion)
P={
'cover':dict(store='bike',word='אלון',wv='alon',vo='bike-cover',mus=('pluck','C-G-Am-F',112,2),lines=[
 [('cover/1.jpg',.39,.29,.60,2.3,'in',{'hook':['רוצים לצאת לרכיבה','על אופניים יבשים ונקיים?'],'hook_size':76}),('cover/2.jpg',0,.27,.665,2.3,'out',{'hook':['רוצים לצאת לרכיבה','על אופניים יבשים ונקיים?'],'hook_size':76,'hook_hold':True})],
 [('cover/4.jpg',.09,0,.82,3.0,'in',{'cap':'כיסוי אחד לגשם, לאבק ולשמש'}),('cover/1.jpg',.39,.29,.60,3.0,'out',{'cap':'האופניים מוגנים בחוץ'})],
 [('cover/7.jpg',.02,.08,.90,2.2,'in',{'cap':'פורסים בערב, מסירים בבוקר'}),('cover/2.jpg',0,.27,.665,2.4,'in',{'cap':'יותר מ-2,000 נמכרו, 94.6% חיובי'})]]),
'gloves':dict(store='bike',word='חצב',wv='hatzav',vo='bike-xrdgloves',mus=('drive','Em-C-G-D',118,0),lines=[
 [('gloves/2.jpg',.2,.15,.78,2.5,'in',{'hook':['מתחשק לכם רכיבה ארוכה','עם ידיים שמרגישות בנוח?'],'hook_size':78}),('gloves/3.jpg',.12,.1,.88,2.3,'out',{'hook':['מתחשק לכם רכיבה ארוכה','עם ידיים שמרגישות בנוח?'],'hook_size':78,'hook_hold':True})],
 [('gloves/5.jpg',.16,.28,.70,3.0,'in',{'cap':'ריפוד שמרכך את המכות מהדרך'}),('gloves/4.jpg',.38,.36,.62,2.5,'in',{'cap':'בד גמיש, צמוד ליד'})],
 [('gloves/2.jpg',.2,.15,.78,2.3,'out',{'cap':'האצבעות נשארות חופשיות'}),('gloves/1.jpg',.03,.12,.92,2.4,'in',{'cap':'חנות רשמית, 95.8% חיובי'})]]),
'neck':dict(store='bike',word='נרקיס',wv='narkis',vo='bike-facecover',mus=('electro','Am-Dm-E-Am',120,1),lines=[
 [('neck/4.jpg',.1,.05,.85,3.0,'in',{'hook':['איזה כיף לצאת לרכיבה','כשחם ונעים בפנים!'],'hook_size':84}),('neck/4.jpg',.28,.08,.46,2.8,'in',{'hook':['איזה כיף לצאת לרכיבה','כשחם ונעים בפנים!'],'hook_size':84,'hook_hold':True})],
 [('neck/1.jpg',0,0,1,4.7,'in',{'cap':'לפנים ולצוואר, מתחת לקסדה'})],
 [('neck/5.jpg',.2,.52,.47,2.0,'in',{'cap':'פליז נעים, שעוזר לעצור רוח'}),('neck/4.jpg',.1,.05,.85,2.4,'out',{'cap':'יותר מ-10,000 נמכרו, 96.6% חיובי'})]]),
'light':dict(store='bike',word='זמיר',wv='zamir',vo='bike-cutoff',mus=('electro','Dm-Bb-C-Am',126,-2),lines=[
 [('light/3.jpg',0,.31,.69,2.6,'in',{'hook':['רוצים לראות את הדרך','ולהיות נעימים לאחרים?'],'hook_size':88}),('light/6.jpg',0,.42,.55,2.3,'out',{'hook':['רוצים לראות את הדרך','ולהיות נעימים לאחרים?'],'hook_size':88,'hook_hold':True})],
 [('light/2.jpg',.5,.5,.5,4.0,'in',{'cap':'האור נחתך בקו ישר למעלה'})],
 [('light/2.jpg',.55,.58,.42,2.0,'in',{'cap':'מאיר את הכביש, לא את העיניים'}),('light/4.jpg',.33,.33,.66,2.4,'in',{'cap':'יותר מ-1,000 נמכרו, 97.1% חיובי'})]]),
'gan':dict(store='photo',word='דרור',wv='dror',vo='photo-gan65',mus=('bounce','C-G-Am-F',110,-1),lines=[
 [(G+'video.mp4',.22,0,27.2,2.0,'v',{'hook':['יוצאים לטיול צילום','עם תיק קל יותר?']}),(G+'video.mp4',.22,0,5.0,1.9,'v',{'hook':['יוצאים לטיול צילום','עם תיק קל יותר?'],'hook_hold':True})],
 [(G+'video.mp4',.2,0,25.0,2.4,'v',{'cap':'שלוש יציאות במטען אחד'}),(G+'img_03.jpg',.05,.22,.78,2.3,'in',{'cap':'למצלמה, לטלפון ולמחשב'})],
 [(G+'video.mp4',.2,0,22.0,1.4,'v',{'cap':'שקע אחד בקיר'}),(G+'img_01.jpg',.2,.25,.75,2.9,'in',{'cap':'יותר מ-7,000 נמכרו, 98.1% חיובי'})]]),
'cpl':dict(store='photo',word='כרכום',wv='karkom',vo='photo-cpl',mus=('chill','Em-C-G-D',100,3),lines=[
 [(C+'img_03.jpg',.2,0,.69,4.5,'in',{'hook':['רוצים שמיים כחולים','כבר ברגע הצילום?']})],
 [(C+'video.mp4',.19,0,9.0,2.4,'v',{'cap':'מבריגים על העדשה'}),(C+'video.mp4',.07,0,15.0,2.2,'v',{'cap':'ומסובבים לאט'})],
 [(C+'img_03.jpg',.02,.3,.39,2.4,'in',{'cap':'ההשתקפויות במים נחלשות'}),(C+'img_05.jpg',.1,.05,.75,2.4,'in',{'cap':'יותר מ-1,000 נמכרו, 97.6% חיובי'})]]),
}
from PIL import Image
def run(c): subprocess.run(c,shell=True,check=True)
for n in (sys.argv[1:] or P):
  p=P[n]; W=f'/home/claude/nb/{n}'; os.makedirs(W,exist_ok=True); segs=[]; t=0; k=0; L=[]
  for li,line in enumerate(p['lines'],1):
    for si,(f,x,y,s,d,m,ex) in enumerate(line):
      f=f if f[0]=='/' else S+f; o=f'{W}/{k}.mp4'
      if m=='v': vf=f"crop=720:720:{int(x*1280)}:0,scale=1080:1080:flags=lanczos,fps=30,setsar=1"; inp=f'-ss {s} -t {d} -i "{f}"'
      else:
        w,h=Image.open(f).size; q=int(min(s*w,w-x*w,h-y*h)); N=int(d*30); z=f'1+0.10*on/{N}' if m=='in' else f'1.10-0.10*on/{N}'
        vf=f"crop={q}:{q}:{int(x*w)}:{int(y*h)},scale=2160:2160:flags=lanczos,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={N}:s=1080x1080:fps=30,setsar=1"; inp=f'-i "{f}"'
      run(f'ffmpeg -v error -y {inp} -vf "{vf}" -t {d} -r 30 -an -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p {o}')
      L.append(f"file '{o}'"); g={'t':[round(t,3),round(t+d,3)],**ex}
      if si==0: g['voice']=f"{A}reel-{p['vo']}-0{li}.mp3"
      segs.append(g); t+=d; k+=1
  open(f'{W}/l.txt','w').write('\n'.join(L)); run(f'ffmpeg -v error -y -f concat -safe 0 -i {W}/l.txt -c copy {W}/src.mp4')
  st,pr,b,tr=p['mus']
  for v in ('tt','ig'):
    sp=dict(kit_dir=f"/home/claude/brand/{p['store']}",layout='square',vh=1080,sq_y=440,hook_y=185,cap_gap=50,follow_dur=4.3,follow_voice=A+'reel-camp-flextail-follow.mp3',src=W+'/src.mp4',workdir=f'{W}/w_{v}',out=f'/home/claude/nb/{n}-{v}.mp4',music_style=st,music_prog=pr,music_bpm=b,music_transpose=tr,music_seed=len(n)*7+b,segments=segs)
    sp.update(dict(cta_mode='site',site=f"myripo.com/{p['store']}-store",cta_dur=4.2,cta_voice=A+'reel-bike-site.mp3') if v=='tt' else dict(keyword=p['word'],cta_dur=6.7,cta_voice=f"{A}reel-{p['store']}-word-{p['wv']}.mp3"))
    json.dump(sp,open(f'{n}_{v}.json','w'),ensure_ascii=False,indent=1)
