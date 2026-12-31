import json,re,base64,io
from PIL import Image
d=json.load(open('/home/claude/repos/bs/data/products.json')); d=d if isinstance(d,list) else d.get('products',d)
N=lambda x: float(re.sub(r'[^\d.]','',str(x)) or 0)
I=[
('flat','פנצ׳ר באמצע הדרך','flat',lambda c,g:c=='pumps' or (c=='tires' and g in('tubes','tubeless','liners')),
 {'1005010287685046':'מנפחת בלי מאמץ. לבדוק שהלחץ מתאים לצמיג שלכם.','1005008561994201':'לתיקון פנימית בצד הדרך, בלי לחכות לדבק.','1005005989880664':'רק למי שרוכב עם צמיגי טיובלס.'}),
('night','חושך בדרך הביתה','night',lambda c,g:(c,g)==('lights','front'),
 {'1005007628477562':'מספיק לרחוב מואר ולשביל. נטען בכבל רגיל.','1005012924098336':'לדרך חשוכה, ומחזיק גם את מחשב הדרך.','1005009892823220':'לרכיבה בדרך חשוכה, עם שליטה חכמה.'}),
('seen','לא רואים אותי מאחור','seen',lambda c,g:(c,g) in(('lights','rear'),('lights','mirrors')),
 {'1005010288468134':'מאיר לאחור וגם מתריע כשרכב מתקרב.','1005007635018664':'מתחבר לאוכף או למוט האוכף.','1005008034152428':'מתחזק לבד כשבולמים.'}),
('theft','פחד מגניבה','theft',lambda c,g:(c,g) in(('ebike','theft'),('lights','locks')),
 {'1005007681921140':'לנעילה ארוכה ברחוב. כבד יותר, וזה חלק מהעניין.','1005007407042386':'לעצירות קצרות. מתקפל ונוסע איתכם.','1005006685603946':'תוספת למנעול, לא במקומו.'}),
('seat','כואב לשבת','seat',lambda c,g:(c,g)==('cockpit','saddles'),
 {'1005008059171947':'להתחיל מכאן: כיסוי על האוכף שכבר יש לכם.','1005005150340760':'חריץ מרכזי ואף קצר. למדוד את הרוחב לפני שמזמינים.','1005008119325241':'מאוורר, עם חריץ מרכזי.'}),
('phone','הטלפון רועד על הכידון','phone',lambda c,g:c=='phone',
 {'1005007899526003':'חמישה טפרים שאוחזים מכל הצדדים. גם לחשמליים.','1005007429496715':'אלומיניום עם נעילה.','1005007899826500':'הטלפון בתוך תיק, מאחורי חלון מגע.'}),
('tools','משהו השתחרר בדרך','tools',lambda c,g:c=='tools',
 {'1005007942092189':'כלי אחד לכיס, שש־עשרה פעולות.','1005012822336278':'למי שרוצה גם רצ׳ט וביטים, עם נרתיק.','1005011596788538':'שהכלים יחכו תמיד מתחת לאוכף.'}),
('brakes','הבלמים חורקים','brakes',lambda c,g:(c,g)==('drivetrain','brakes'),
 {'1005006114758950':'רפידות מלוכלכות או שחוקות הן סיבה נפוצה לחריקה. להתאים את הצורה לישנה.','1005006391271428':'קרמיות, לשימנו B01S ו־B05S בלבד.','1005006399848606':'רזין, לשימנו B01S בלבד.'}),
('carry','אין איפה לשים דברים','carry',lambda c,g:c=='bags',
 {'1005006299234684':'13 ליטר, עם מייצב שמונע נדנוד.','1005007307189141':'20 ליטר בצד. צריך סבל על האופניים.','1005009676618677':'נתלה על המזלג או על הסבל.'}),
('water','המים מתחממים','water',lambda c,g:c=='bottles',
 {'1005008753045544':'מבודד, שומר על קור.','1005005037894031':'נרתיק מבודד על הכידון, לבקבוק שכבר יש לכם.','1005009411115035':'2 ליטר לתיק שתייה, לרכיבות ארוכות.'}),
]
idx={str(p['id']):k for k,p in enumerate(d)}
ok=lambda p:p.get('status')!='missing' and N(p['rating'])>=95 and N(p['sold'])>=100
out=[]
for k,l,_,f,w in I:
    rel=sorted({i for i,p in enumerate(d) if p.get('status')!='missing' and f(p['collection'],p.get('group',''))}|{idx[x] for x in w})
    pas=[i for i in rel if ok(d[i])]; assert all(idx[x] in pas for x in w),k
    out.append(dict(k=k,l=l,rel=rel,pas=pas,win=[dict(i=idx[x],id=x,t=d[idx[x]]['title'],w=y,r=N(d[idx[x]]['rating']),s=int(N(d[idx[x]]['sold']))) for x,y in w.items()]))
    print(k,len(rel),len(pas))
C=128; A=Image.new('RGB',(16*C,15*C))
for i,p in enumerate(d):
    m=Image.open(f"img/{p['id']}.jpg").convert('RGB'); s=min(m.size); m=m.crop(((m.width-s)//2,(m.height-s)//2,(m.width+s)//2,(m.height+s)//2)).resize((C,C),Image.LANCZOS); A.paste(m,(i%16*C,i//16*C))
A.save('atlas.jpg',quality=80)
u=lambda f,t:f'data:image/{t};base64,'+base64.b64encode(open(f,'rb').read()).decode()
json.dump(dict(n=len(d),intents=out),open('d.json','w'),ensure_ascii=False)
json.dump(dict(atlas=u('atlas.jpg','jpeg'),logo=u('/home/claude/repos/bs/logo.png','png'),cut={w['id']:u(f"img/{w['id']}.webp",'webp') for o in out for w in o['win']}),open('m.json','w'))
