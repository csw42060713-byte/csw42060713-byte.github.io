"""셔틀콕 시인성 확인 — 상대 코트 벽 앞(고공) 셔틀 캡처"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9114
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'vis'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(700)
    for stage in ['school', 'national']:
        page.evaluate("""(stage) => {
          const S = window.__SR;
          S.setTier(stage === 'school' ? 0 : 2);
          S.start({ diff: 'mid', view: '3p' });
          for (let i = 0; i < 40; i++) S.step(1 / 60);
          const G = S.G, sh = G.sh;
          G.phase = 'rally';
          sh.x = 0.4; sh.y = 3.2; sh.z = 3.0; sh.vx = -0.2; sh.vy = 3.4; sh.vz = -3.4;
          sh.landed = false; sh.net = false; sh.caught = false; sh.ceiling = false; sh.serveHold = false;
          for (let i = 0; i < 46; i++) S.step(1 / 60);
        }""", stage)
        page.screenshot(path=os.path.join(OUT, 'v1261-%s-%s.png' % (TAG, stage)), timeout=60000, animations='disabled')
    print(json.dumps({'errors': errs[:3]}))
    ctx.close(); browser.close()
