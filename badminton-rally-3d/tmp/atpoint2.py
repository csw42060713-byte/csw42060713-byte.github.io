import http.server, os, socketserver, threading, json
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/badminton-rally-3d/badminton-rally-3d'
EXE='/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB='/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address=True
httpd=socketserver.TCPServer(('127.0.0.1',9127),lambda *a,**k: http.server.SimpleHTTPRequestHandler(*a,directory=ROOT,**k))
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=EXE,env=dict(os.environ,LD_LIBRARY_PATH=LIB),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,locale='ko-KR')
    pg=c.new_page(); pg.goto('http://127.0.0.1:9127/?test=1',wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true',timeout=45000)
    pg.evaluate("() => window.__SR.step(0.4)")
    pg.evaluate("""() => { const G=window.__SR.G; window.__SR.start({diff:'mid',view:'1p'});
      G.match.points.me=11; G.match.points.ai=7; G.match.winner='me'; G.match.sets={me:2,ai:0};
      G.match.setHistory=[{me:11,ai:7},{me:11,ai:9}]; window.__SR.end(); }""")
    pg.evaluate("() => window.__SR.step(0.3)")
    pg.wait_for_timeout(400)
    print(json.dumps(pg.evaluate("""() => {
      const res = {};
      res.at = [735,740,745].map(y => [y, document.elementsFromPoint(195,y).slice(0,3).map(e=>e.tagName+(e.id?'#'+e.id:'')+'.'+(e.className||''))]);
      const img = document.getElementById('res-card').getBoundingClientRect();
      const wrap = document.querySelector('.res-card-wrap').getBoundingClientRect();
      res.img = [Math.round(img.x), Math.round(img.y), Math.round(img.width), Math.round(img.height)];
      res.wrap = [Math.round(wrap.x), Math.round(wrap.y), Math.round(wrap.width), Math.round(wrap.height)];
      res.complete = document.getElementById('res-card').complete;
      res.natural = [document.getElementById('res-card').naturalWidth, document.getElementById('res-card').naturalHeight];
      return res;
    }"""), ensure_ascii=False))
    b.close()
