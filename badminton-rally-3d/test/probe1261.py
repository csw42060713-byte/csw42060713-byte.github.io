"""v1.26.1 — 준비자세 비틀림 + 점프 스매시 자세 실측 프로브"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9101
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

PROBE = r"""
() => {
  const S = window.__SR, b = S.body(), T = window.THREE;
  const R = b.root;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return v; };
  const rel = (v) => [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)];
  const shL = wp(b.armL.shoulder), shR = wp(b.armR.shoulder);
  const hipL = wp(b.legL.hip), hipR = wp(b.legR.hip);
  const ankL = wp(b.legL.ankle), ankR = wp(b.legR.ankle);
  // 어깨선/골반선이 몸 정면축에서 얼마나 돌아갔나(atan2(dx, dz)) — 정면이 -z
  const ang = (a, c) => +(Math.atan2(a.x - c.x, -(a.z - c.z)) * 180 / Math.PI).toFixed(1);
  return {
    root: { pos: R.position.toArray().map(v => +v.toFixed(3)), yawDeg: +(R.rotation.y * 180 / Math.PI).toFixed(1) },
    body: { yawDeg: +(b.body.rotation.y * 180 / Math.PI).toFixed(1), rollDeg: +(b.body.rotation.z * 180 / Math.PI).toFixed(1) },
    hipsYawDeg: +(b.hips.rotation.y * 180 / Math.PI).toFixed(1),
    torsoYawDeg: +(b.torso.rotation.y * 180 / Math.PI).toFixed(1),
    torsoPitchDeg: +(b.torso.rotation.x * 180 / Math.PI).toFixed(1),
    torsoRollDeg: +(b.torso.rotation.z * 180 / Math.PI).toFixed(1),
    headYawDeg: +(b.head.rotation.y * 180 / Math.PI).toFixed(1),
    shoulderLineDeg: ang(shL, shR),      // 0 = 정면과 수평, + = 왼어깨 뒤/오른어깨 앞
    hipLineDeg: ang(hipL, hipR),
    shoulders: [rel(shL), rel(shR)], hips: [rel(hipL), rel(hipR)],
    ankles: [rel(ankL), rel(ankR)],
    hand: rel(wp(b.armL.hand)), racketHead: b.racketHead ? rel(wp(b.racketHead)) : null,
    armL: { sx: +b.armL.shoulder.rotation.x.toFixed(2), z: +b.armL.shoulder.rotation.z.toFixed(2), y: +b.armL.shoulder.rotation.y.toFixed(2) },
    armR: { sx: +b.armR.shoulder.rotation.x.toFixed(2), z: +b.armR.shoulder.rotation.z.toFixed(2) },
    gazeYaw: +(b.gazeYaw || 0).toFixed(2),
    faceYaw: b.root.userData.faceYaw,
  };
}
"""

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
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(700)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.8); }")
    page.evaluate("() => { document.querySelector('#hud').classList.add('hidden'); }")
    # 실제 랠리 대기: serve 후 시간을 흘려 보내며 준비자세 유지
    for i in range(6):
        page.evaluate("() => window.__SR.step(0.35)")
        rows.append({'t': round(0.8 + 0.35 * (i + 1), 2), **page.evaluate(PROBE)})
    print(json.dumps({'idle': rows, 'errors': errs[:5]}, ensure_ascii=False))
    ctx.close()
    browser.close()
