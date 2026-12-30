from ids import S
import json,subprocess,os,glob
from PIL import Image,ImageOps,ImageDraw
from concurrent.futures import ThreadPoolExecutor
D={'camping':('/home/claude/camping-store','FETCH_HEAD'),'bike':('bike','HEAD'),'photo':('photo','HEAD')}
def g(s,*a): return subprocess.run(['git','-C',D[s][0],*a],capture_output=True).stdout
posts=[]
for f in glob.glob('/tmp/claude-tool-results/*/toolu_*.txt'):
    try:d=json.load(open(f))
    except Exception: continue
    if isinstance(d,dict):
        for p in d.get('data',[]):
            if isinstance(p,dict) and 'text' in p: posts.append((p['publicationDate']['dateTime'][:10],p['text']+' '+(p.get('firstCommentText') or '')))
        for r in d.get('rows',[]): posts.append((r[0],' '.join(map(str,r[1:]))))
print(len(posts))
for s,ids in S.items():
    P={str(p['id']):p for p in json.loads(g(s,'show',D[s][1]+':data/products.json'))['products']}
    tree=g(s,'ls-tree','-r','--name-only',D[s][1],'media').decode().split('\n')
    cells=[]
    for r,i in enumerate(ids):
        p=P[i]; code=p.get('link','')[-8:]; hits=sorted({a for a,t in posts if code and code in t})
        fs=[x for x in tree if f'/{i}/' in x and x.endswith(('jpg','png','webp'))][:6]
        print(s,r,p['title'],'|',p.get('link'),len(fs),'published:',hits)
        os.makedirs(f'im/{i}',exist_ok=True); L=[]
        for n,x in enumerate(fs):
            q=f'im/{i}/{n}.jpg'; open(q,'wb').write(g(s,'show',D[s][1]+':'+x)); L.append(q)
        q=f'im/{i}/m.jpg'; u=(p.get('img') or '').replace('ae-pic-a1.aliexpress-media.com','ae01.alicdn.com')
        if u: subprocess.run(['curl','-s','-m','30','-o',q,u]); L.append(q)
        cells.append(L)
    o=Image.new('RGB',(7*200,len(ids)*200),'gray')
    for r,L in enumerate(cells):
        for c,q in enumerate(L):
            try:o.paste(ImageOps.contain(Image.open(q).convert('RGB'),(196,196)),(c*200,r*200))
            except Exception as e: print(q,e)
        ImageDraw.Draw(o).text((4,r*200+4),str(r),fill='red')
    o.save(f'c-{s}.jpg')
