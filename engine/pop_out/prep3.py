import asyncio,re,sys,cv2,numpy as np,os,functools,threading,http.server
from playwright.async_api import async_playwright
ROOT,HASH,ID,KEY,D,PORT=sys.argv[1:7]; PORT=int(PORT); os.makedirs(D+'/sc',exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start()
FIX="""()=>{document.querySelectorAll('bdi').forEach(b=>{if(/\\d+\\$/.test(b.textContent)){const p=b.previousSibling;if(p&&p.nodeType==3)p.data=p.data.replace(/(החל מ|כ)[־-]/,'');b.remove()}});
const w=document.createTreeWalker(document.body,4);let n,h=[];while(n=w.nextNode())if(/(החל מ|כ)[-־]\\d+\\$/.test(n.data))h.push(n);h.forEach(n=>n.data=n.data.replace(/(החל מ|כ)[-־]\\d+\\$/g,''))}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for mode in('full','empty'):
      c=await b.new_context(viewport={'width':432,'height':768},device_scale_factor=2.5,is_mobile=True,has_touch=True); pg=await c.new_page()
      async def r(route):
        u=route.request.url
        if KEY in u or (ID in u and 'img_01' in u): return await route.fulfill(path=f"{D}/p_{mode}.jpg",content_type='image/jpeg')
        if u.startswith(f'http://localhost:{PORT}'): return await route.continue_()
        k=re.search(r'aliexpress-media\.com/(kf/.*)',u)
        if k: return await route.continue_(url='https://ae01.alicdn.com/'+k.group(1))
        if 'alicdn' in u: return await route.continue_()
        await route.abort()
      await pg.route('**/*',r); await pg.goto(f'http://localhost:{PORT}/index.html#{HASH}'); await pg.wait_for_timeout(4000); await pg.evaluate(FIX)
      J="(()=>{const i=[...document.querySelectorAll('img')].find(i=>(i.src.includes('%s')||i.src.includes('%s'))&&i.getBoundingClientRect().width>200);if(!i)return null;const r=i.getBoundingClientRect();const c=i.closest('article,li,.card')||i.parentElement.parentElement;const b=[...c.querySelectorAll('a,button')].filter(x=>x.textContent.includes('לקנייה')).map(x=>x.getBoundingClientRect())[0]||{};return [scrollY+r.top,r.left,r.width,r.height,b.top-r.top,b.height,b.left,b.width]})()"%(KEY,ID)
      R=await pg.evaluate(J)
      if not R: print('NOT FOUND',D); await pg.screenshot(path=D+'/dbg.png'); return
      go=lambda y: pg.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})")
      Y=R[0]-191.6; H=await pg.evaluate("document.documentElement.scrollHeight"); sg=1 if Y+2900<H else -1
      for q in range(0,2400,400): await go(Y+sg*q); await pg.wait_for_timeout(500 if mode=='full' else 100)
      await pg.evaluate(FIX); R=await pg.evaluate(J); Y=R[0]-191.6; await go(Y); await pg.wait_for_timeout(1200)
      if mode=='full':
        print(D,[round(x*2.5) for x in R[1:]]); open(D+'/rect.txt','w').write(' '.join(str(x*2.5) for x in R[1:]))
        for k in range(25):
          s=1-(1-k/24)**3; await go(Y+sg*2000*(1-s)); await pg.wait_for_timeout(60); await pg.screenshot(path=f'{D}/sc/{k:02d}.png')
      else: await pg.screenshot(path=D+'/sc/empty.png')
    await b.close()
asyncio.run(main())
