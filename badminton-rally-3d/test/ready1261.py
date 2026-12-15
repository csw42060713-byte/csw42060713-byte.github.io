"""v1.26.1 준비자세 실측 — poseLab(ready/defend/recv) 어깨선·골반선·발선 각도"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9107
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

MEAS = r"""
() => {
  const S = window.__SR, b = S.body(), T = window.THREE, R = b.root;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return v; };
  const ang = (a, c) => +(Math.atan2(a.x - c.x, a.z - c.z) * 180 / Math.PI).toFixed(1);
  const shL = wp(b.armL.shoulder), shR = wp(b.armR.shoulder);
  const hpL = wp(b.legL.hip), hpR = wp(b.legR.hip);
  const anL = wp(b.legL.ankle), anR = wp(b.legR.ankle);
  const toeL = wp(b.legL.ankle), toeR = wp(b.legR.ankle);
  const tof = (o) => { const v = new T.Vector3(0, 0, 1); o.localToWorld(v); return v; };
  return {
    hipsY: +(b.hips.rotation.y * 180 / Math.PI).toFixed(1),
    bodyYaw: +(b.body.rotation.y * 180 / Math.PI).toFixed(1),
    bodyRoll: +(b.body.rotation.z * 180 / Math.PI).toFixed(1),
    torsoYaw: +(b.torso.rotation.y * 180 / Math.PI).toFixed(1),
    torsoPitch: +(b.torso.rotation.x * 180 / Math.PI).toFixed(1),
    torsoRoll: +(b.torso.rotation.z * 180 / Math.PI).toFixed(1),
    headYaw: +(b.head.rotation.y * 180 / Math.PI).toFixed(1),
    // 어깨선·골반선·발선: 몸 정면(+z) 기준 각도. 0이면 정면에 나란함
    shoulderLine: ang(shL, shR) - 90, hipLine: ang(hpL, hpR) - 90, footLine: ang(anL, anR) - 90,
    shX: [+shL.x.toFixed(3), +shR.x.toFixed(3)], shZ: [+shL.z.toFixed(3), +shR.z.toFixed(3)],
    anX: [+anL.x.toFixed(3), +anR.x.toFixed(3)], anZ: [+anL.z.toFixed(3), +anR.z.toFixed(3)],
    hipsX: [+hpL.x.toFixed(3), +hpR.x.toFixed(3)],
    armL: [+b.armL.shoulder.rotation.x.toFixed(2), +b.armL.shoulder.rotation.z.toFixed(2), +b.armL.shoulder.rotation.y.toFixed(2)],
  };
}
"""
CASES = [
    ('ready', dict(ready=1, crouch=0.12)),
    ('ready-gaze', dict(ready=1, crouch=0.12, gaze=dict(yaw=0.3, pitch=0.2))),
    ('prep', dict(ready=1, crouch=0.2, prep=1)),
    ('defend', dict(ready=1, crouch=0.5, defend=1)),
    ('recv', dict(ready=1, crouch=0.3, recv=1)),
]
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
    for name, st in CASES:
        page.evaluate("(o) => window.__SR.poseLab(o, 60)", st)
        m = page.evaluate(MEAS)
        m['case'] = name
        out.append(m)
    print(json.dumps({'rows': out, 'errors': errs[:3]}, ensure_ascii=False))
    ctx.close(); browser.close()
