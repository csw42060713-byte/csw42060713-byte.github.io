"""라켓 팔 자세 탐색 — armTestL 로 관절값을 직접 넣고 손/라켓헤드 위치를 잽니다."""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9103
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

MEAS = r"""
() => {
  const S = window.__SR, b = S.body(), T = window.THREE, R = b.root;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  return { sh: wp(b.armL.shoulder), el: wp(b.armL.elbow), hand: wp(b.armL.hand), head: wp(b.head), rh: b.racketHead ? wp(b.racketHead) : null };
}
"""

CANDS = json.loads(os.environ['CANDS'])
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(600)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); }")
    out = []
    for c in CANDS:
        page.evaluate("(c) => window.__SR.poseLab({ ready: 1, crouch: 0.2, armTestL: c }, 34)", c)
        m = page.evaluate(MEAS)
        m['c'] = c
        out.append(m)
    print(json.dumps({'rows': out, 'errors': errs[:3]}, ensure_ascii=False))
    ctx.close(); browser.close()
