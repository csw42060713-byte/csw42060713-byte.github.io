"""v1.26.1 점프 스매시 실제 경로 캡처 — 점프 → 스윙 → 착지 연속 프레임"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9109
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

CAM = {  # 라켓이 위로 뻗어도 잘리지 않게 타깃을 높이고 조금 멀리
    'q34': "S.camAt(P.x - 2.6, 1.7, P.z + 2.6, P.x, 1.45, P.z, 52);",
    'side': "S.camAt(P.x - 3.4, 1.7, P.z + 0.2, P.x, 1.45, P.z, 52);",
    'back': "S.camAt(P.x, 1.75, P.z - 3.4, P.x, 1.45, P.z, 52);",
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
    page.wait_for_timeout(600)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.5); document.querySelector('#hud').classList.add('hidden'); }")

    # 점프 → 공중에서 점프 스매시 스윙 (실제 게임과 같은 호출 경로)
    page.evaluate("""() => { const S = window.__SR, b = S.body(); S.G.phase = 'rally'; S.input.lastStroke = null; S.G.phase = 'rally';
      S.jump(); b.swing('jumpSmash'); return { jy: +b.jumpY.toFixed(2) }; }""")
    rows = []
    for i in range(56):
        page.evaluate("() => window.__SR.step(1/60)")
        st = page.evaluate("""() => { const b = window.__SR.body(), s = b.swingState, T = window.THREE, R = b.root;
          const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(2), +v.y.toFixed(2), +(v.z - R.position.z).toFixed(2)]; };
          return { f: 0, t: s ? +s.t.toFixed(2) : null, jy: +b.jumpY.toFixed(2), scT: +b.scT.toFixed(2),
            rh: b.racketHead ? wp(b.racketHead) : null, hand: wp(b.armL.hand),
            ankL: wp(b.legL.ankle), ankR: wp(b.legR.ankle) }; }""")
        st['f'] = i
        rows.append(st)
        if i % 4 == 0:
            for v, js in CAM.items():
                page.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
                page.screenshot(path=os.path.join(OUT, 'v1261-%s-js-f%02d-%s.png' % (TAG, i, v)))
    print(json.dumps({'errors': errs[:5], 'frames': rows}, ensure_ascii=False))
    ctx.close(); browser.close()
