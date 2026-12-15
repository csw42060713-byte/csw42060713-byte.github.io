"""v1.26.2 — 오른발/왼발 매핑 확인 + 스매시 발 순서 캡처 (다리 표식 L/R, 라켓 손 좌표)"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9130
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

VIEWS = {
    'behind': "const P = S.state().p; S.camAt(P.x, 1.35, P.z - 3.2, P.x, 0.95, P.z, 48);",
    'front': "const P = S.state().p; S.camAt(P.x, 1.1, P.z + 3.2, P.x, 0.9, P.z, 46);",
    'side': "const P = S.state().p; S.camAt(P.x + 4.0, 1.3, P.z + 0.2, P.x, 1.0, P.z, 50);",
}
CASES = [
    ('smash-p10', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.10), scHold=0.10 * 0.5)),
    ('smash-load', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.20), scHold=0.20 * 0.5)),
    ('smash-drop', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.30), scHold=0.30 * 0.5)),
    ('smash-hit', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.46), scHold=0.46 * 0.5)),
    ('smash-land', dict(ready=1, crouch=0.22, prep=1, swing=dict(type='smash', p=0.62), scHold=0.62 * 0.5)),
    ('jsm-load', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=dict(type='jumpSmash', p=0.22), scHold=0.22 * 0.56)),
    ('jsm-cross', dict(ready=1, crouch=0.2, jump=0.55, jumpVy=0.0, swing=dict(type='jumpSmash', p=0.33), scHold=0.33 * 0.56)),
    ('jsm-hit', dict(ready=1, crouch=0.2, jump=0.62, jumpVy=-0.6, swing=dict(type='jumpSmash', p=0.42), scHold=0.42 * 0.56)),
    ('jsm-land', dict(ready=1, crouch=0.2, jump=0.7, jumpVy=-1.2, swing=dict(type='jumpSmash', p=0.62), scHold=0.62 * 0.56)),
]
rows = {}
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
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); document.querySelector('#hud').classList.add('hidden'); window.__SR.legDebug(true); }")
    for name, st in CASES:
        page.evaluate("(x) => window.__SR.poseLab(x, 55)", st)
        info = page.evaluate("() => window.__SR.legDebug(true)")
        rows[name] = info
        for v, js in VIEWS.items():
            page.evaluate("() => { const S = window.__SR; %s }" % js)
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-legs-%s.png' % (name, v)))
    print(json.dumps({'rows': rows, 'errors': errs[:4]}, ensure_ascii=False, indent=1))
    ctx.close(); browser.close()
