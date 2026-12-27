import json,subprocess,glob
A='/home/claude/voice-studio/audio/reel-camp-';C='552:552:12:458'
def S(a,b,sp=1,**k):return dict(t=[a,b],crop=C,speed=sp,**k)
c3='פותחים, מחברים גז, ומבשלים'
seg=[S(76.7,81.3,hook=['ארוחה חמה מהמחבת','עם נוף מסביב'],hook_size=92,voice=A+'boxstove-01.mp3'),
S(10.8,16.3,1.75,cap='יוצאת מתיק קטן',voice=A+'boxstove-02.mp3'),
S(27.0,30.6,2.1,cap=c3,voice=A+'boxstove-03.mp3'),S(43.2,46.4,2.1,cap=c3,cap_hold=True),S(52.6,53.9,1,cap=c3,cap_hold=True),
S(48.2,51.7,1,cap='הוזמנה ונוסתה בשטח',voice=A+'boxstove-04.mp3')]
json.dump(dict(kit_dir='/home/claude/brand/camping',layout='square',vh=1080,sq_y=440,hook_y=185,cap_gap=50,src=glob.glob('/mnt/user-data/uploads/3396aa67*')[0],segments=seg,follow_voice=A+'flextail-follow.mp3',follow_dur=4.3,music_style='bounce',music_prog='F-G-Em-Am',music_bpm=104,music_transpose=1,music_seed=31,workdir='/home/claude/rc/w3',out='/home/claude/rc/field_stove.mp4',cta_mode='site',site='myripo.com/camping-store',cta_voice='/home/claude/voice-studio/audio/reel-bike-site.mp3',cta_dur=4.2),open('spec_field_stove.json','w'),ensure_ascii=False,indent=1)
