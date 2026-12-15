"""성장 화면(능력치 업그레이드) 캡처 — 비용 표시 확인"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9116
LOCAL = len(sys.argv) > 1 and sys.argv[1] == '--local'
if LOCAL:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1261' % PORT
else:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1261&test=1'
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for (w, h, label) in [(390, 844, '390'), (320, 568, '320')]:
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(900)
        info = page.evaluate("""() => {
          document.querySelector('#growth-btn').click();
          const cards = [...document.querySelectorAll('[data-stat-panel] .uc-card')].map(c => ({
            stat: c.dataset.stat,
            btn: c.querySelector('.uc-btn') ? c.querySelector('.uc-btn').innerText.replace(/\\n/g, ' ') : null,
            disabled: c.querySelector('.uc-btn') ? c.querySelector('.uc-btn').disabled : null,
          }));
          const panel = document.querySelector('[data-stat-panel]');
          if (panel) panel.scrollIntoView();
          return { cards, coins: (document.querySelector('#g-coins') || {}).textContent };
        }""")
        page.wait_for_timeout(400)
        page.screenshot(path=os.path.join(OUT, 'v1261-live-growth-%s.png' % label), timeout=60000, animations='disabled')
        print(label, json.dumps({'info': info, 'errs': errs[:3]}, ensure_ascii=False))
        ctx.close()
    browser.close()
