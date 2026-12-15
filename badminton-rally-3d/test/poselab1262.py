"""v1.26.1 자세 캡처 — poseLab 고정 자세의 정면/후면/위/측면"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = sys.argv[3] if len(sys.argv) > 3 else '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9108
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

VIEWS = {
    'front': "S.camAt(P.x, 1.05, P.z + 3.0, P.x, 0.95, P.z, 42);",
    'back':  "S.camAt(P.x, 1.05, P.z - 3.0, P.x, 0.95, P.z, 42);",
    'side':  "S.camAt(P.x + 3.0, 1.15, P.z + 0.1, P.x, 0.95, P.z, 42);",
    'top':   "S.camAt(P.x + 0.02, 3.3, P.z - 0.75, P.x, 1.0, P.z, 46);",
    'q34':   "S.camAt(P.x + 2.3, 1.25, P.z + 2.3, P.x, 1.0, P.z, 44);",
    'q34b':  "S.camAt(P.x - 2.3, 1.25, P.z + 2.3, P.x, 1.0, P.z, 44);",
}
CASES = [
    ('ready', dict(ready=1, crouch=0.12)),
    ('defend', dict(ready=1, crouch=0.5, defend=1)),
    ('recv', dict(ready=1, crouch=0.3, recv=1)),
    ('prep', dict(ready=1, crouch=0.2, prep=1)),
    ('jsm-load', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=dict(type='jumpSmash', p=0.30), scHold=0.30 * 0.56)),
    ('jsm-cross', dict(ready=1, crouch=0.2, jump=0.55, jumpVy=0.0, swing=dict(type='jumpSmash', p=0.55), scHold=0.55 * 0.56)),
    ('jsm-hit', dict(ready=1, crouch=0.2, jump=0.62, jumpVy=-0.6, swing=dict(type='jumpSmash', p=0.62), scHold=0.62 * 0.56)),
    ('jsm-land', dict(ready=1, crouch=0.3, jump=0.12, jumpVy=-2.0, swing=dict(type='jumpSmash', p=0.86), scHold=0.86 * 0.56)),
]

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
    page.wait_for_timeout(600)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); document.querySelector('#hud').classList.add('hidden'); }")
    for name, st in CASES:
        page.evaluate("(o) => window.__SR.poseLab(o, 60)", st)
        rows = page.evaluate("""() => { const b = window.__SR.body(), T = window.THREE, R = b.root;
          const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(2), +v.y.toFixed(2), +(v.z - R.position.z).toFixed(2)]; };
          return { scT: +b.scT.toFixed(2), torsoY: +(b.torso.rotation.y*57.3).toFixed(1),
            ankL: wp(b.legL.ankle), ankR: wp(b.legR.ankle), bodyY: +b.body.position.y.toFixed(2),
            rh: b.racketHead ? wp(b.racketHead) : null, hand: wp(b.armL.hand) }; }""")
        print(name, rows, file=sys.stderr)
        for v, js in VIEWS.items():
            page.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-%s-%s.png' % (TAG, name, v)))
    print(json.dumps({'errors': errs[:5]}, ensure_ascii=False))
    ctx.close(); browser.close()
