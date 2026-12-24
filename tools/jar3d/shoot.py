import sys,subprocess,time
from playwright.sync_api import sync_playwright
jobs=[a.split('|') for a in sys.argv[1:]]  # name|w|h|query
srv=subprocess.Popen(['python3','-m','http.server','8765','--bind','127.0.0.1'],cwd='/home/claude/jar3d',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for name,w,h,q in jobs:
        pg=b.new_page(viewport={"width":int(w),"height":int(h)});pg.on('console',lambda m:print('C:',m.text[:200]) if m.type in('error',) else None);pg.on('pageerror',lambda e:print('E:',str(e)[:300]))
        t=time.time();pg.goto(f'http://127.0.0.1:8765/still.html?{q}');pg.wait_for_function('window.ready===true',timeout=180000)
        import base64;d=pg.evaluate("document.querySelector('canvas').toDataURL('image/png')");open(f'/home/claude/jar3d/r/{name}.png','wb').write(base64.b64decode(d.split(',')[1]));print(name,round(time.time()-t,1));pg.close()
    b.close()
finally: srv.terminate()
