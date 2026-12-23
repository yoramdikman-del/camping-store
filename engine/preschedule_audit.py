"""בדיקת קדם-תזמון: כל פוסט מתוזמן מול גיליון מילות הקוד ומול האוטומציות שקיימות בפועל ב-Business Suite."""
import json,re,sys,collections,datetime
D='/tmp/claude-tool-results/8fd24b5b-863b-5c73-80cf-c8a689b9fb66/'
F={'bike':['toolu_01CwzuhsAqZMfKNdUX2Xae4Y-b45a9f6f','toolu_01L1zyfWvUUUitbFSNwoiYbe-196347e9'],'camp':['toolu_017SbDCDs1RzJGcrNFaS1qK5-2b7b4cfa'],'photo':['toolu_01Sqdd3TX6H2QeTiTyUz93qi-7f0f1c1c','toolu_01Mh373fx5XG7MgqyLFQSka4-a495a420','toolu_01QtSby2GV8uB526L3HDVqbg-47758cd3']}
HE={'אופניים':'bike','קמפינג':'camp','צילום':'photo'}
rows=json.load(open(D+'toolu_018wx4oh4X3J49ZHqCFPwPXQ-c4a3a247.txt'))['values'][1:]
S={(HE[r[0]],r[3]):(r[2],r[5]) for r in rows if len(r)>5}
LIVE=json.load(open('live.json'))
KW=re.compile(r'כתבו\s*(?:בתגוב(?:ה|ות)\s*)?["״“]([^"״”]+)["״”]')
SITE={'bike':'myripo.com/bike-store','camp':'myripo.com/camping-store','photo':'myripo.com/photo-store'}
R=[];n=0;per=collections.Counter();vids=[]
for s,fs in F.items():
  P={}
  for f in fs:
    for p in json.load(open(D+f+'.txt'))['data']:P[p['uuid']]=p
  for p in sorted(P.values(),key=lambda p:p['publicationDate']['dateTime']):
    t,c=p['text'],p.get('firstCommentText') or ''; when=p['publicationDate']['dateTime'][5:16]
    for pr in p['providers']:
      net=pr['network']; 
      if pr['status']!='PENDING': continue
      n+=1; I=[]; k=KW.findall(t); links=set(re.findall(r's\.click\.aliexpress\.com/e/\w+',t+c))
      if p['draft']: I.append('טיוטה')
      else: per[(s,net,when[:5])]+=1
      if net=='tiktok':
        if k: I.append('מילת קוד בטיקטוק')
        if 'myripo.com' not in t: I.append('אין כתובת חנות'+(' (כתוב "קישור בפרופיל")' if 'בפרופיל' in t else ''))
        elif SITE[s] not in t: I.append('כתובת חנות שגויה')
      else:
        if not k and 'הודעה פרטית' in t: I.append('מבטיח הודעה בלי מילה')
        for w in k:
          if w not in LIVE[s]: I.append(f'אין אוטומציה למילה {w}')
          if (s,w) not in S: I.append(f'המילה {w} לא בגיליון')
          elif links and S[(s,w)][1].split('//')[1] not in links and 'aliexpress' in S[(s,w)][1]: I.append(f'קישור בתגובה שונה מהגיליון ({w}: {S[(s,w)][0]})')
        if not k and links: I.append('יש מוצר אבל אין מילת קוד')
      if 'אלי אקספרס' in t+c or 'AliExpress' in re.sub(r'https?://\S+','',t+c): I.append('שם אלי אקספרס')
      if 'תעקבו' not in t: I.append('אין "תעקבו"')
      if ('aliexpress' in t+c or k or net=='tiktok') and not re.search('עמלה',t+c): I.append('אין גילוי נאות')
      if '₪' in t: I.append('מחיר: לאמת לפני פרסום')
      if not p['autoPublish']: I.append('לא אוטומטי')
      if not p.get('media'): I.append('אין מדיה')
      elif p['media'][0].endswith('.mp4'): vids.append((s,net,when,k[0] if k else '-',p['media'][0]))
      R.append((s,net,when,k,I,t[:45].replace('\n',' '),p['id']))
for (s,net,d),v in per.items():
  if v>1: print('כפול באותו יום',s,net,d,v)
print('posts',n)
C=collections.Counter(re.sub(r'\(.*|למילה.*','',i) for r in R for i in r[4]); print(C)
for r in R:
  J=[i for i in r[4] if i!='אין "תעקבו"']
  if J: print(r[0],r[1],r[2],r[3],J,'|',r[5],r[6])
print('--- no follow:',[(r[0],r[1],r[2]) for r in R if 'אין "תעקבו"' in r[4]].__len__())
json.dump(vids,open('vids.json','w'),ensure_ascii=False)
