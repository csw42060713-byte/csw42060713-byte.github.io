"""v1.26.4 — 재대결 안내가 390·320 화면에서 잘리지 않고 버튼 위에 보이는지"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/badminton-rally-3d/badminton-rally-3d'; OUT='/workspace/downloads'
EXE='/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB='/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address=True
httpd=socketserver.TCPServer(('127.0.0.1',9101),lambda *a,**k: http.server.SimpleHTTPRequestHandler(*a,directory=ROOT,**k))
threading.Thread(target=httpd.serve_forever,daemon=True).start()
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=EXE,env=dict(os.environ,LD_LIBRARY_PATH=LIB),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    for w,h in ((390,844),(320,568)):
        errs=[]
        pg=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,locale='ko-KR').new_page()
        pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        pg.goto('http://127.0.0.1:9101/?test=1&nc=lay',wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true',timeout=40000)
        pg.wait_for_timeout(500)
        r=pg.evaluate("""() => {
          const O = window.__ONLINE;
          O.state='over'; O.willing={me:false,peer:false};
          O._onMsg('rematch',{ r: O._round || 1 });
          const ov=document.getElementById('result'); ov.classList.remove('hidden');
          const nk=document.getElementById('res-online').getBoundingClientRect();
          const bt=document.querySelector('#result .ov-btns').getBoundingClientRect();
          const card=document.querySelector('#result .overlay-card').getBoundingClientRect();
          return { note: nk.toJSON(), btns: bt.toJSON(), card: card.toJSON(),
            sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
            btnLabel: document.getElementById('rematch-btn').textContent,
            noteVisible: nk.height>0 && nk.top>=card.top && nk.bottom<=card.bottom+2,
            overlapsBtns: nk.bottom > bt.top + 1 };
        }""")
        r['errors']=errs[:3]
        out['%dx%d'%(w,h)]=r
        pg.screenshot(path=os.path.join(OUT,'v1264-prompt-%dx%d.png'%(w,h)))
    b.close()
print(json.dumps(out,ensure_ascii=False,indent=1))
