import json
d=json.load(open('d.json')); p=json.load(open('/home/claude/repos/bs/data/products.json')); p=p if isinstance(p,list) else p.get('products',p)
d['gone']=[i for i,x in enumerate(p) if x.get('status')=='missing']; d['live']=len(p)-len(d['gone'])
s=open('src.html').read()
s=s.replace('/*THREE*/',open('npm/node_modules/three/build/three.min.js').read()).replace('/*D*/',json.dumps(d,ensure_ascii=False)).replace('/*M*/',open('m.json').read())
open('index.html','w').write(s); print(len(s)/1e6)
