import http.server, os, socketserver, threading, base64, re
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/badminton-rally-3d/badminton-rally-3d'; OUT='/workspace/downloads'
EXE='/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB='/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address=True
httpd=socketserver.TCPServer(('127.0.0.1',9128),lambda *a,**k: http.server.SimpleHTTPRequestHandler(*a,directory=ROOT,**k))
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=EXE,env=dict(os.environ,LD_LIBRARY_PATH=LIB),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,locale='ko-KR')
    pg=c.new_page(); pg.goto('http://127.0.0.1:9128/?test=1',wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true',timeout=45000)
    pg.evaluate("() => window.__SR.step(0.4)")
    pg.evaluate("""() => { const G=window.__SR.G; window.__SR.start({diff:'mid',view:'1p'});
      G.match.points.me=11; G.match.points.ai=7; G.match.winner='me'; G.match.sets={me:2,ai:0};
      G.match.setHistory=[{me:11,ai:7},{me:11,ai:9}];
      G.matchStats.hits=34; G.matchStats.perfect=24; G.matchStats.rallyBest=14; G.matchStats.winners=6;
      G.matchStats.dna.total=34; G.matchStats.dna.smashMax=126;
      window.__SR.end(); }""")
    pg.evaluate("() => window.__SR.step(0.3)")
    pg.wait_for_timeout(400)
    src = pg.evaluate("() => document.getElementById('res-card').src")
    data = src.split(',',1)[1]
    open(os.path.join(OUT,'v1270-result-card.png'),'wb').write(base64.b64decode(data))
    b.close()
print('ok')
