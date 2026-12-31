import sys,time,subprocess
from playwright.sync_api import sync_playwright as P
out,qs,ts=sys.argv[1],sys.argv[2],[float(x) for x in sys.argv[3:]]
srv=subprocess.Popen([sys.executable,'-m','http.server','8130'],stdout=-3,stderr=-3); time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=540,height=960),device_scale_factor=2); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.text[:400]) if 'ERROR' in m.text else 0)
    g.goto('http://localhost:8130/scene.html'+qs,wait_until='domcontentloaded',timeout=60000); g.wait_for_function('window.ready&&ready()',timeout=60000); g.evaluate('draw(8);draw(10);draw(12);document.fonts.ready'); g.wait_for_timeout(600)
    end=g.evaluate('END'); t0=time.time()
    for i,t in enumerate(ts or [k/30 for k in range(int(end*30))]):
        g.evaluate('t=>draw(t)',t); g.screenshot(path=f'{out}/{i:04d}.jpg',type='jpeg',quality=95,timeout=90000)
    print(time.time()-t0)
finally: srv.terminate()
