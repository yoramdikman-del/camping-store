import asyncio,json,os,re
from playwright.async_api import async_playwright
R='/home/claude/repos/ps/'
P=json.load(open(R+'data/products.json')); P=P if isinstance(P,list) else P.get('products') or next(v for v in P.values() if isinstance(v,list))
by={p['img'].split('/kf/')[-1]:p['id'] for p in P if '/kf/' in p.get('img','')}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for sec,pid in(('phone','1005011609923941'),('lighting','1005010639102921')):
      c=await b.new_context(viewport={'width':432,'height':768},device_scale_factor=2.5,is_mobile=True,has_touch=True)
      pg=await c.new_page()
      async def r(route):
        u=route.request.url
        if u.startswith('http://localhost'): return await route.continue_()
        k=u.split('/kf/')[-1] if '/kf/' in u else None
        f=R+f'media/{by.get(k)}/img_01.jpg'
        if k and os.path.exists(f): return await route.fulfill(path=f,content_type='image/jpeg')
        await route.abort()
      await pg.route('**/*',r)
      await pg.goto(f'http://localhost:8123/index.html#{sec}'); await pg.wait_for_timeout(2500)
      H=await pg.evaluate('document.documentElement.scrollHeight')
      for y in range(0,H,500): await pg.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})"); await pg.wait_for_timeout(120)
      await pg.evaluate("scrollTo({top:0,behavior:'instant'})"); await pg.wait_for_timeout(500)
      info=await pg.evaluate("""(pid)=>{
        const w=document.createTreeWalker(document.body,4);let n,h=[];while(n=w.nextNode())if(/\\$|₪/.test(n.data)&&n.parentElement.tagName!='SCRIPT')h.push(n);
        const t=h.map(n=>n.data.trim());h.forEach(n=>n.data=n.data.replace(/(החל מ-|כ-)?\\s*[$₪]?\\d[\\d.]*\\s*[$₪]?/g,''));
        document.querySelectorAll('.pimg').forEach(a=>{const i=a.querySelector('img');if(i&&i.src.includes('logo.png'))a.parentElement.style.display='none'});
        const o=[...document.querySelectorAll('.pimg')].filter(a=>a.offsetWidth).map(a=>{const i=a.querySelector('img').getBoundingClientRect(),c=a.parentElement.getBoundingClientRect();return [a.dataset.id,a.dataset.title,...[i.left,scrollY+i.top,i.width,i.height,scrollY+c.top,c.height].map(v=>Math.round(v*2.5))]});
        return {t,o,pos:getComputedStyle(document.querySelector('header')).position}}""",pid)
      json.dump(info,open(sec+'.json','w'),ensure_ascii=False); print(sec,info['t'][:6],info['pos']); [print(o) for o in info['o'][:14]]
      await pg.wait_for_timeout(300); await pg.screenshot(path=sec+'.png',full_page=True)
    await b.close()
asyncio.run(main())
