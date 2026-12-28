import asyncio,re,sys,cv2,numpy as np,os,functools,threading,http.server
from playwright.async_api import async_playwright
S,ROOT,HASH,ID,IMG,D,PORT=sys.argv[1:8]; PORT=int(PORT)
im=cv2.imread(IMG); h,w=im.shape[:2]
if S=='camp':
    al=cv2.imread('cam/lamp.png',-1)[...,3]; m=np.zeros((h,w),np.uint8); m[0:592,280:650]=(al>8)*255; m=cv2.dilate(m,np.ones((13,13)))
    sm=cv2.resize(im,(250,250),interpolation=cv2.INTER_AREA); e=cv2.resize(cv2.GaussianBlur(cv2.inpaint(sm,cv2.resize(m,(250,250)),5,cv2.INPAINT_TELEA),(0,0),5),(w,h))
    M=cv2.GaussianBlur(m,(0,0),4)[...,None]/255.; e=(im*(1-M)+e*M).astype(np.uint8); e[592:]=im[592:]
else:
    e=im.copy(); e[95:]=255; e[60:95,300:]=255   # לבן נקי, הלוגו נשאר
    a1=im
cv2.imwrite(D+'/p_full.jpg',im,[1,96]); cv2.imwrite(D+'/p_empty.jpg',e,[1,96])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start()
FIX="""()=>{document.querySelectorAll('bdi').forEach(b=>{if(/\\d+\\$/.test(b.textContent)){const p=b.previousSibling;if(p&&p.nodeType==3)p.data=p.data.replace(/(החל מ|כ)[־-]/,'');b.remove()}})}"""
KEY=re.search(r'kf/(\w+)',open('/tmp/'+S+'.key').read()).group(1)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); os.makedirs(D+'/sc',exist_ok=True)
    for mode in('full','empty'):
      c=await b.new_context(viewport={'width':432,'height':768},device_scale_factor=2.5,is_mobile=True,has_touch=True); pg=await c.new_page(); st={'m':mode}
      async def r(route):
        u=route.request.url
        if KEY in u or (ID in u and 'img_01' in u): return await route.fulfill(path=f"{D}/p_{st['m']}.jpg",content_type='image/jpeg')
        if u.startswith(f'http://localhost:{PORT}'): return await route.continue_()
        k=re.search(r'aliexpress-media\.com/(kf/.*)',u)
        if k: return await route.continue_(url='https://ae01.alicdn.com/'+k.group(1))
        if 'alicdn' in u: return await route.continue_()
        await route.abort()
      await pg.route('**/*',r); await pg.goto(f'http://localhost:{PORT}/index.html#{HASH}'); await pg.wait_for_timeout(4000); await pg.evaluate(FIX)
      J="(()=>{const i=[...document.querySelectorAll('img')].find(i=>(i.src.includes('%s')||i.src.includes('%s'))&&i.getBoundingClientRect().width>200);if(!i)return null;const r=i.getBoundingClientRect();return [scrollY+r.top,r.left,r.width,r.height,i.src]})()"%(KEY,ID)
      R=await pg.evaluate(J); print(mode,R)
      if not R: await pg.screenshot(path=D+'/dbg.png'); return
      Y=R[0]-191.6
      go=lambda y: pg.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})")
      sgn=1 if Y<2100 else -1
      if mode=='full':
        for q in range(0,2600,400): await go(Y+sgn*q); await pg.wait_for_timeout(600)
        await pg.evaluate(FIX); R=await pg.evaluate(J); Y=R[0]-191.6; print(R,'Y',Y); await go(Y); await pg.wait_for_timeout(1000)
        for k in range(25):
          s=1-(1-k/24)**3; await go(Y+sgn*2000*(1-s)); await pg.wait_for_timeout(60); await pg.screenshot(path=f'{D}/sc/{k:02d}.png')
      else: await go(Y); await pg.wait_for_timeout(1500); await pg.evaluate(FIX); await pg.screenshot(path=D+'/sc/empty.png')
    await b.close()
asyncio.run(main())
