"""v1.27.1 스윙 자세 캡처 — 구질별 단계(테이크백·드롭·임팩트·팔로우스루·리커버리) 측/정면/3/4

  python3 test/cap1271.py [tag] [only]
"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9125
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'now'
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

VIEWS = {
    'side': "const P = S.state().p; S.camAt(P.x + 4.2, 1.55, P.z + 0.4, P.x, 1.35, P.z, 50);",
    'front': "const P = S.state().p; S.camAt(P.x + 0.2, 1.55, P.z + 4.4, P.x, 1.35, P.z, 50);",
    'q34': "const P = S.state().p; S.camAt(P.x + 3.0, 1.75, P.z + 3.0, P.x, 1.3, P.z, 52);",
}

def rows():
    base = [
        ('smash', dict(ready=1, crouch=0.22), 0.5),
        ('jumpSmash', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4), 0.56),
        ('clear', dict(ready=1, crouch=0.22), 0.46),
        ('drop', dict(ready=1, crouch=0.22), 0.46),
        ('drive', dict(ready=1, crouch=0.24), 0.46),
        ('serve', dict(ready=1, crouch=0.14, serveHold=True), 0.46),
        ('lift', dict(ready=1, crouch=0.3, front=1), 0.46),
        ('hairpin', dict(ready=1, crouch=0.3, front=1), 0.46),
    ]
    out = []
    for typ, st, dur in base:
        if ONLY and typ not in ONLY: continue
        if typ in ('smash', 'jumpSmash', 'clear', 'drop'):
            phases = [('1takeback', 0.30), ('2drop', 0.42), ('3impact', 0.62), ('4follow', 0.80), ('5recover', 0.92)]
        elif typ == 'drive':
            phases = [('1takeback', 0.30), ('2impact', 0.52), ('3follow', 0.72), ('4recover', 0.90)]
        elif typ == 'serve':
            phases = [('1ready', 0.15), ('2push', 0.45), ('3contact', 0.60), ('4follow', 0.85)]
        elif typ in ('lift', 'hairpin'):
            phases = [('1takeback', 0.30), ('2contact', 0.50), ('3follow', 0.78)]
        else:
            phases = [('1takeback', 0.30), ('2impact', 0.50), ('3follow', 0.80)]
        for nm, p in phases:
            s = dict(st)
            if typ == 'jumpSmash':
                if p >= 0.62: s.update(jump=0.62, jumpVy=-0.6)
                elif p >= 0.45: s.update(jump=0.55, jumpVy=0.0)
            s['swing'] = {'type': typ, 'p': p}
            if typ in ('smash', 'jumpSmash', 'clear', 'drop', 'drive'):
                s['scHold'] = p * dur
            out.append((typ, nm, s))
    return out

res = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1271' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(600)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); document.querySelector('#hud').classList.add('hidden'); }")
    for typ, nm, st in rows():
        o = page.evaluate("(x) => window.__SR.poseLab(x, 45)", st)
        res.append({'type': typ, 'phase': nm, 'p': st['swing']['p'], 'racketHead': o['racketHead'],
                    'hand': o['hand'][0], 'torsoX': o['torsoX'], 'torsoY': o['torsoY'],
                    'ankle': o['ankle'], 'hipY': o['hipY']})
        for v, js in VIEWS.items():
            page.evaluate("() => { const S = window.__SR; %s }" % js)
            page.screenshot(path=os.path.join(OUT, 'v1271-%s-%s-%s-%s.png' % (TAG, typ, nm, v)))
    print(json.dumps({'rows': res, 'errors': errs[:4]}, ensure_ascii=False))
    ctx.close(); browser.close()
