"""v1.26.2 — 스매시·점프 스매시 어깨 회전 캡처 (자세 고정 + 실제 스윙 연속 프레임)

  python3 test/cap1262.py [tag]
"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = sys.argv[3] if len(sys.argv) > 3 else '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9122
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'now'
SKIN = sys.argv[2] if len(sys.argv) > 2 else 'gym'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

VIEWS = {
    'front': "const P = S.state().p; S.camAt(P.x, 1.35, P.z + 4.3, P.x, 1.25, P.z, 50);",
    'side': "const P = S.state().p; S.camAt(P.x + 4.3, 1.45, P.z + 0.3, P.x, 1.3, P.z, 50);",
    'back': "const P = S.state().p; S.camAt(P.x, 1.45, P.z - 4.3, P.x, 1.3, P.z, 50);",
    'q34': "const P = S.state().p; S.camAt(P.x + 3.1, 1.7, P.z + 3.1, P.x, 1.25, P.z, 52);",
    'top': "const P = S.state().p; S.camAt(P.x + 0.02, 3.8, P.z - 1.0, P.x, 1.15, P.z, 52);",
}

CASES = [
    ('1-takeback', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.20), scHold=0.10)),
    ('2-drop', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.28), scHold=0.14)),
    ('3-impact', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.41), scHold=0.205)),
    ('4-follow', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.55), scHold=0.275)),
    ('j1-takeback', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=dict(type='jumpSmash', p=0.22), scHold=0.22 * 0.56)),
    ('j2-drop', dict(ready=1, crouch=0.2, jump=0.52, jumpVy=0.1, swing=dict(type='jumpSmash', p=0.29), scHold=0.29 * 0.56)),
    ('j3-impact', dict(ready=1, crouch=0.2, jump=0.62, jumpVy=-0.6, swing=dict(type='jumpSmash', p=0.37), scHold=0.37 * 0.56)),
    ('j4-follow', dict(ready=1, crouch=0.2, jump=0.7, jumpVy=-1.2, swing=dict(type='jumpSmash', p=0.55), scHold=0.55 * 0.56)),
    ('c1-clear-load', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='clear', p=0.20), scHold=0.10)),
    ('c2-clear-hit', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='clear', p=0.44), scHold=0.22)),
    ('d1-drop-load', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='drop', p=0.28), scHold=0.14)),
    ('d2-drop-hit', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='drop', p=0.38), scHold=0.19)),
    ('h1-hairpin', dict(ready=1, crouch=0.3, front=1, swing=dict(type='hairpin', p=0.55), scHold=0.28)),
    ('u1-lift', dict(ready=1, crouch=0.3, front=1, swing=dict(type='lift', p=0.55), scHold=0.28)),
    ('v1-drive', dict(ready=1, crouch=0.24, prep=1, swing=dict(type='drive', p=0.45), scHold=0.22)),
]

rows = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1262' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(650)
    page.evaluate("(s) => { if (window.__SR.courtSkin) window.__SR.courtSkin(s); window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.5); document.querySelector('#hud').classList.add('hidden'); }", SKIN)

    for name, st in CASES:
        o = page.evaluate("(x) => window.__SR.poseLab(x, 55)", st)
        rows.append({'case': name, 'torsoY_deg': round(o['torsoY'] * 57.2958, 1), 'torsoX': o['torsoX'],
                     'shoulderL': o['shoulder'][0], 'shoulderR': o['shoulder'][1], 'racketHead': o['racketHead']})
        for v, js in VIEWS.items():
            page.evaluate("() => { const S = window.__SR; %s }" % js)
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-%s-%s-%s.png' % (TAG, SKIN, name, v)))

    # 실제 스윙 연속 프레임 — 하이클리어를 띄운 뒤 스매시
    page.evaluate("""() => {
      const S = window.__SR;
      S.setupRally({ x: 0.2, y: 3.9, z: -0.4, vx: 0, vy: 0.6, vz: 1.4, px: 0.15, pz: -3.4 });
      S.step(0.05);
      S.camAt(3.0, 1.35, -2.4, 0.2, 1.5, -3.4, 46);
    }""")
    page.screenshot(path=os.path.join(OUT, 'v1262-%s-%s-live-before.png' % (TAG, SKIN)))
    page.evaluate("() => { const S = window.__SR; S.body().swing('smash'); }")
    for i in range(10):
        page.evaluate("() => window.__SR.step(1/60)")
        page.evaluate("() => { const S = window.__SR; const P = S.state().p; S.camAt(P.x + 3.0, 1.35, P.z + 1.0, P.x, 1.55, P.z, 46); }")
        page.screenshot(path=os.path.join(OUT, 'v1262-%s-%s-live-%02d.png' % (TAG, SKIN, i)))
    print(json.dumps({'rows': rows, 'errors': errs[:4]}, ensure_ascii=False, indent=1))
    ctx.close(); browser.close()
