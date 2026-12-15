"""v1.26.1 — 준비자세·점프스매시 캡처 (전/후면·측면·위)"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9102
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

VIEWS = {
    'front': "const P = S.state().p; S.camAt(P.x, 1.05, P.z + 3.0, P.x, 0.95, P.z, 42);",
    'back':  "const P = S.state().p; S.camAt(P.x, 1.05, P.z - 3.0, P.x, 0.95, P.z, 42);",
    'side':  "const P = S.state().p; S.camAt(P.x + 3.0, 1.15, P.z + 0.1, P.x, 0.95, P.z, 42);",
    'side2': "const P = S.state().p; S.camAt(P.x - 3.0, 1.15, P.z + 0.1, P.x, 0.95, P.z, 42);",
    'top':   "const P = S.state().p; S.camAt(P.x, 3.2, P.z - 0.9, P.x, 0.9, P.z, 45);",
}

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
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(700)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(1.6); }")
    page.evaluate("() => { document.querySelector('#hud').classList.add('hidden'); }")

    def shot(name):
        for v, js in VIEWS.items():
            page.evaluate("() => { const S = window.__SR; %s }" % js)
            page.screenshot(path=os.path.join(OUT, 'v1261-%s-%s-%s.png' % (TAG, name, v)))

    # 1) 준비자세 (랠리 대기, idle)
    page.evaluate("() => window.__SR.step(0.5)")
    shot('ready')

    # 2) 점프 스매시 — 실제 점프 발동 경로(jumpSmash)로 시간 흐름 캡처
    info = page.evaluate("""() => {
      const S = window.__SR, b = S.body();
      S.jump();
      b.swing('jumpSmash');
      return { state: !!b.swingState };
    }""")
    for i in range(11):
        page.evaluate("() => window.__SR.step(1/60)")
        st = page.evaluate("""() => { const b = window.__SR.body(); const s = b.swingState;
          return s ? { t: +s.t.toFixed(3), p: +(s.t / s.dur).toFixed(2), jy: +b.jumpY.toFixed(2), scT: +b.scT.toFixed(2) } : null; }""")
        print(i, st, file=sys.stderr)
        shot('jsm%02d' % i)

    print(json.dumps({'errors': errs[:5], 'jumpStart': info}, ensure_ascii=False))
    ctx.close()
    browser.close()
