
import sys,time
from playwright.sync_api import sync_playwright as P
A,B,only=float(sys.argv[1]),float(sys.argv[2]),[float(x) for x in sys.argv[3:]]
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=540,height=960),device_scale_factor=2); g.on('pageerror',lambda e:print('ERR',e)); g.goto('http://localhost:8123/_v.html',wait_until='domcontentloaded'); g.wait_for_timeout(3000)
    g.evaluate("Object.keys(M.cut);[...new Set(D.intents.slice(0,4).flatMap(i=>i.win.map(w=>w.id)))].map(i=>{const x=new Image;x.src='/solutions/cut/'+i+'.webp'})"); g.wait_for_timeout(500); t0=time.time()
    for k in range(int(B*30)):
        t=k/30
        if only:
            g.evaluate('F(1/30)')
            if any(abs(t-o)<.016 for o in only): g.wait_for_timeout(250); g.screenshot(path=f'v/t{t:.1f}.jpg',type='jpeg',quality=80,timeout=90000)
            continue
        g.evaluate('F(1/30)')
        if t<A: continue
        if k in(43,44,45,345,346): g.wait_for_timeout(400)
        g.screenshot(path=f'v/f/{k:04d}.jpg',type='jpeg',quality=95,timeout=90000)
    print(time.time()-t0)
