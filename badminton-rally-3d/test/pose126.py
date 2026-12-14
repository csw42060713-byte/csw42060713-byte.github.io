"""SMASH RALLY 3D v1.26 — 전 자세·전 스텝 실측 + 캡처

모든 스텝(준비·스플릿·전진·후진·사이드 셔플·대각 런지·점프 착지·리커버리)과
모든 타구 자세(서브 숏/롱·리시브·클리어·스매시·점프 스매시·드롭·헤어핀·드라이브·
사이드 수비 포/백·슬라이딩)를 poseLab 으로 고정해 관절·발·라켓 헤드 좌표를 재고,
정면/측면 비교 컷을 저장합니다.
"""
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9094
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

MEASURE = r"""
() => {
  const S = window.__SR, b = S.body(), T = window.THREE, R = b.root;
  const wp = (o, dx, dy, dz) => { const v = new T.Vector3(dx || 0, dy || 0, dz || 0); o.localToWorld(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const hand = wp(b.armL.hand), head = b.racketHead ? wp(b.racketHead) : null;
  const el = wp(b.armL.elbow), sh = wp(b.armL.shoulder);
  const ankL = wp(b.legL.ankle), ankR = wp(b.legR.ankle);
  const dist = (a, c) => +Math.hypot(a[0]-c[0], a[1]-c[1], a[2]-c[2]).toFixed(3);
  return {
    hipY: +b.hips.position.y.toFixed(3),
    hipL: +b.legL.hip.rotation.x.toFixed(2), hipR: +b.legR.hip.rotation.x.toFixed(2),
    kneeL: +b.legL.knee.rotation.x.toFixed(2), kneeR: +b.legR.knee.rotation.x.toFixed(2),
    spreadL: +b.legL.hip.rotation.z.toFixed(2), spreadR: +b.legR.hip.rotation.z.toFixed(2),
    footY: [+b.legL.ankle.position.y.toFixed(3), +b.legR.ankle.position.y.toFixed(3)],
    ankY: [ankL[1], ankR[1]],
    stance: dist([ankL[0], 0, ankL[2]], [ankR[0], 0, ankR[2]]),
    torso: [+b.torso.rotation.x.toFixed(2), +b.torso.rotation.y.toFixed(2)],
    head: [+b.head.rotation.x.toFixed(2)],
    shoulder: sh, elbow: el, hand, head3: head,
    handHead: head ? dist(head, hand) : null,
    headUp: head ? +(head[1] - sh[1]).toFixed(3) : null,
    elbowBelow: +(sh[1] - el[1]).toFixed(3),
    scT: +b.scT.toFixed(2), serveK: +b.serveK.toFixed(2), recvK: +b.recvK.toFixed(2),
    defK: +b.defK.toFixed(2), sideDef: +b.sideDef.toFixed(2), lunge: +b.lunge.toFixed(2),
    swing: b.swingState ? { type: b.swingState.type, p: +(b.swingState.t / b.swingState.dur).toFixed(2) } : null,
    nan: [b.hips.position.y, b.torso.rotation.x, hand[1], ankL[1]].some(v => !isFinite(v)),
  };
}
"""

CASES = [
    ('ready',        dict(ready=1, crouch=0.12), 50),
    ('split',        dict(ready=1, crouch=0.16), 50, None, 'split'),
    ('step-fwd',     dict(ready=1, crouch=0.2, speed=3.4, vx=0, vz=2.6), 26),
    ('step-back',    dict(ready=1, crouch=0.2, speed=3.4, vx=0, vz=-2.6), 26),
    ('shuffle-side', dict(ready=1, crouch=0.22, speed=3.0, vx=2.4, vz=0), 24),
    ('lunge',        dict(ready=1, crouch=0.4, lunge=1, speed=1.2, vz=2.2), 40),
    ('land',         dict(ready=1, crouch=0.5, land=1), 30),
    ('recover',      dict(ready=1, crouch=0.3, speed=0.6, vz=-0.8), 20),
    ('defend',       dict(ready=1, crouch=0.5, defend=1), 50),
    ('sideDef',      dict(ready=1, crouch=0.5, defend=1, sideDef=1, sideDefDir=1), 50),
    ('slide',        dict(ready=1, crouch=0.6, slide=1, speed=2.6, vz=2.4), 44),
    ('serve',        dict(ready=1, crouch=0.14, serveHold=True), 70),
    ('recv',         dict(ready=1, crouch=0.3, recv=1), 60),
    ('clear@p62',    dict(ready=1, crouch=0.2, swing=dict(type='clear', p=0.62)), 44),
    ('smash@p62',    dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.62)), 44),
    ('drop@p62',     dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.62)), 44),
    ('hairpin@p62',  dict(ready=1, crouch=0.5, swing=dict(type='hairpin', p=0.62)), 44),
    ('drive@p55',    dict(ready=1, crouch=0.3, swing=dict(type='drive', p=0.55)), 40),
    ('lift@p62',     dict(ready=1, crouch=0.4, swing=dict(type='lift', p=0.62)), 44),
    ('kill@p55',     dict(ready=1, crouch=0.5, swing=dict(type='kill', p=0.55)), 40),
    ('jumpSmash@p70',dict(ready=1, crouch=0.2, jump=0.5, swing=dict(type='jumpSmash', p=0.70)), 40),
    ('smashBackhand@p62', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.62, bh=True)), 44),
]

rows = []
shots = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=126' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(700)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.6); }")
    page.evaluate("() => { document.querySelector('#hud').classList.add('hidden'); }")

    for case in CASES:
        name, st, n = case[0], case[1], case[2]
        kind = case[4] if len(case) > 4 else None
        page.evaluate("() => { const b = window.__SR.body(); b.split = 0; b.splitPow = 1; }")
        if kind == 'split':
            page.evaluate("() => { const b = window.__SR.body(); b.split = 0.17; b.splitPow = 1.1; }")
        page.evaluate("(o) => window.__SR.poseLab(o.st, o.n)", {'st': st, 'n': n})
        m = page.evaluate(MEASURE)
        m['case'] = name
        rows.append(m)
        # 정면 / 측면 컷
        page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x, 1.15, P.z - 3.1, P.x, 0.95, P.z, 40); }")
        page.screenshot(path=os.path.join(OUT, 'v126-pose-%s-front.png' % name))
        page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x + 3.0, 1.2, P.z - 0.4, P.x, 0.95, P.z, 40); }")
        page.screenshot(path=os.path.join(OUT, 'v126-pose-%s-side.png' % name))
        shots.append(name)

    print(json.dumps({'rows': rows, 'errors': errs[:5]}, ensure_ascii=False))
    ctx.close()
    browser.close()
