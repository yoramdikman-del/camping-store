import asyncio,re,cv2,numpy as np
from playwright.async_api import async_playwright
im=cv2.imread('/home/claude/yoramdikman-del/photo-store/media/1005003416182958/img_01.jpg')
g=cv2.GaussianBlur(np.repeat(im[:,4:14].mean(1,keepdims=True),800,1).astype(np.float32),(1,31),0).astype(np.uint8)
a=im.copy(); a[0:130,600:800]=g[0:130,600:800]; cv2.imwrite('p_full.jpg',a,[1,96])
e=a.copy(); al=cv2.imread('c/hero.png',-1)[...,3]
m=np.zeros((800,800),np.uint8); m[190:700,150:680]=(al>5)*255; m=cv2.dilate(m,np.ones((17,17)))
m[690:790,:]=255
m[:290,:285]=0
M=cv2.GaussianBlur(m,(0,0),4)[...,None]/255.
e=(a*(1-M)+g*M).astype(np.uint8); cv2.imwrite('p_empty.jpg',e,[1,96])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for mode in('full','empty'):
      c=await b.new_context(viewport={'width':432,'height':768},device_scale_factor=2.5,is_mobile=True,has_touch=True)
      pg=await c.new_page()
      async def r(route):
        u=route.request.url
        if '1005003416182958' in u and u.split('?')[0].endswith(('.jpg','.webp','.png')): return await route.fulfill(path=f'p_{mode}.jpg',content_type='image/jpeg')
        if u.startswith('http://localhost'): return await route.continue_()
        k=re.search(r'aliexpress-media\.com/(kf/.*)',u)
        if k: return await route.continue_(url='https://ae01.alicdn.com/'+k.group(1))
        if 'alicdn' in u: return await route.continue_()
        await route.abort()
      await pg.route('**/*',r)
      await pg.goto('http://localhost:8123/index.html#phone'); await pg.wait_for_timeout(4000)
      Y=await pg.evaluate("""()=>{const w=document.createTreeWalker(document.body,4);let n,h=[];while(n=w.nextNode())if(/(החל מ-|כ-)\\d+\\$/.test(n.data))h.push(n);h.forEach(n=>n.data=n.data.replace(/(החל מ-|כ-)\\d+\\$/g,''));
        document.documentElement.style.scrollBehavior='auto';
        const i=[...document.querySelectorAll('img')].find(i=>i.src.includes('1005003416182958'));return [scrollY+i.getBoundingClientRect().top-191.7,h.length]}"""); print(Y)
      Y=await pg.evaluate("(()=>{const i=[...document.querySelectorAll('img')].find(i=>i.src.includes('1005003416182958')&&i.getBoundingClientRect().width>300);return scrollY+i.getBoundingClientRect().top-191.7})()"); print(Y)
      if mode=='full':
        for y in range(int(Y),int(Y)+2600,400): await pg.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})"); await pg.wait_for_timeout(700)
        await pg.evaluate(f"scrollTo({{top:{Y},behavior:'instant'}})"); await pg.wait_for_timeout(1500)
        N=24
        for k in range(N+1):
          t=k/N; s=1-(1-t)**3
          await pg.evaluate(f"scrollTo({{top:{Y+2000*(1-s)},behavior:'instant'}})"); await pg.wait_for_timeout(60); await pg.screenshot(path=f'sc/{k:02d}.png')
      else:
        await pg.evaluate(f"scrollTo({{top:{Y},behavior:'instant'}})"); await pg.wait_for_timeout(1500); await pg.screenshot(path='sc/empty.png')
    await b.close()
asyncio.run(main())
