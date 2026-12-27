import json,subprocess,sys
P='/home/claude/yoramdikman-del/photo-store/media/%s/video.mp4';B='/home/claude/yoramdikman-del/bike-store/media/%s/video.mp4'
V='/home/claude/voice-studio/audio/'
def S(a,b,crop,cap=None,hook=None,speed=1):
    d={'t':[a,b],'crop':crop}
    if cap:d['cap']=cap
    if hook:d['hook']=hook
    if speed!=1:d['speed']=speed
    return d
def base(kit,site,src,name,m):
    return dict(kit_dir='/home/claude/brand/'+kit,layout='square',vh=1080,sq_y=440,hook_y=185,cap_gap=50,follow_dur=4.3,cta_dur=4.2,cta_mode='site',site=site,follow_voice=V+'reel-camp-flextail-follow.mp3',cta_voice=V+'reel-bike-site.mp3',src=src,workdir=f'/home/claude/nb/w_{name}',out=f'/home/claude/nb/{name}.mp4',music_style=m[0],music_prog=m[1],music_bpm=m[2],music_transpose=m[3],music_seed=m[4])
ph=lambda i,n,m:base('photo','myripo.com/photo-store',P%i,n,m)
J={}
q='720:720:0:%d'
J['heater']=(ph('1005006353004433','jjc-heater-photo-tt',('chill','F-G-Em-Am',98,1,11)),[
 S(25.0,27.4,q%120,hook=['העדשה מתכסה','באדים בלילה?']),
 S(9.9,12.0,q%120,'רצועה שנכרכת על העדשה'),
 S(14.0,15.7,q%120,'מתחברת לסוללה ניידת'),
 S(16.2,18.0,q%120,'3 דרגות חום'),
 S(27.6,34.6,q%120,'האדים נעלמים. הדגמת היצרן',speed=2.2),
 S(37.0,38.9,q%120,'לצילום לילה ובוקר לח',speed=.9)])
J['tripod']=(ph('1005004626847608','kf-tripod-photo-tt',('pluck','Am-F-C-G',106,-1,12)),[
 S(19.1,21.0,'640:640:560:80',hook=['התחרטתם','על החצובה הראשונה?']),
 S(6.1,7.7,'640:640:560:0','נפתחת מהר, ביד אחת'),
 S(12.1,14.0,'640:640:420:80','ראש כדורי: מכוונים לכל זווית'),
 S(24.2,26.0,'640:640:560:80','יציבה גם בשטח'),
 S(29.1,30.8,'640:640:560:80','גם למאקרו, גם לנוף'),
 S(31.6,32.2,'480:480:400:200','יותר מ-500 רכישות, 97% חיובי',speed=.3)])
J['case']=(ph('32820718193','jjc-lenscase-photo-tt',('bounce','C-G-Am-F',114,2,13)),[
 S(35.4,37.6,'720:720:400:0',hook=['חול או רסס מים','הגיעו לעדשה?']),
 S(26.4,28.4,'720:720:330:0','נרתיק מרופד לעדשה'),
 S(19.0,21.8,'720:720:220:0','מבחן נפילה של היצרן'),
 S(29.4,31.4,'720:720:400:0','כיס לפילטרים ולכרטיסים'),
 S(49.8,52.0,'720:720:260:0','מתחבר לחגורה'),
 S(56.0,58.0,'720:720:320:0','יותר מ-200 רכישות, 98.8% חיובי')])
J['blower']=(ph('1005006574202853','jjc-blower-photo-tt',('electro','Em-C-G-D',114,0,14)),[
 S(28.1,30.3,q%60,hook=['נקודות שחורות','על הצילום?']),
 S(13.0,14.7,q%120,'משפך אוויר של JJC'),
 S(16.1,17.9,q%120,'מנקה את החיישן, בלי לגעת בו'),
 S(20.1,22.0,q%120,'וגם את העדשה'),
 S(23.4,25.0,q%200,'נתלה על רצועת התרמיל'),
 S(36.3,38.3,q%60,'יותר מ-1,400 רכישות, 98% חיובי')])
bk=lambda s,n,m:base('bike','myripo.com/bike-store',s,n,m)
J['brake']=(bk('/home/claude/ps/brake_src.mp4','rockbros-taillight-bike-tt',('electro','Am-F-C-G',122,-2,15)),[
 S(4.5,6.6,'540:540:370:10',hook=['הפנס האחורי','נגמר לכם באמצע?']),
 S(16.0,18.4,'600:600:420:0','זזים? הוא נדלק לבד'),
 S(7.1,8.9,'570:570:580:0','עומדים? הוא נכבה לבד'),
 S(24.0,25.9,'580:580:350:0','עד 30 שעות הבהוב, לפי היצרן'),
 S(41.2,42.9,'570:570:480:0','נטען ב-USB'),
 S(59.0,60.6,'720:720:380:0','יותר מ-5,600 רכישות, 97.6% חיובי')])
J['pump']=(bk(B%'1005007099789216','cycplus-pump-bike-tt',('drive','Em-C-G-D',114,1,16)),[
 S(37.0,37.9,'720:720:290:0',hook=['נמאס לשאוב','ביד?'],speed=.45),
 S(26.1,28.6,'580:580:400:0','בוחרים לחץ על המסך'),
 S(24.2,24.9,'560:560:360:160','עד 150 PSI',speed=.45),
 S(36.0,37.0,'720:720:250:0','נכנסת לתושבת על השלדה',speed=.6),
 S(42.6,44.6,'500:500:780:110','מטעינה גם את הטלפון'),
 S(46.8,48.0,'640:640:300:40','ויש בה פנס חירום',speed=.6)])
for k,(b,s) in J.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]:continue
    b['segments']=s; json.dump(b,open(f'spec_{k}.json','w'),ensure_ascii=False,indent=1)
    r=subprocess.run(['python3','/home/claude/camping-store/engine/build_video_reel.py',f'spec_{k}.json'],capture_output=True,text=True);print(k,r.returncode,r.stdout[-200:],r.stderr[-600:])
    t=0;ts=[]
    for x in s: d=(x['t'][1]-x['t'][0])/x.get('speed',1);ts.append(t+d*.75);t+=d
    ts+=[t+2,t+6]
    for i,z in enumerate(ts): subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(z),'-i',b['out'],'-frames:v','1','-vf','scale=230:-1',f'f_{k}_{i}.jpg'])
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+sum([['-i',f'f_{k}_{i}.jpg'] for i in range(8)],[])+['-filter_complex','hstack=8',f'q_{k}.jpg'])
