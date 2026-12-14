"""백핸드 숏서브 팔 자세 탐색 — 라켓 팔(armL)·셔틀 팔(armR) 목표 좌표에 맞는 관절값 찾기"""
import http.server
import itertools
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9085
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

M = r"""
() => {
  const S = window.__SR, b = S.body(), T = window.THREE, R = b.root;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const ang = (a, b2, c) => {
    const v1 = [a[0]-b2[0], a[1]-b2[1], a[2]-b2[2]], v2 = [c[0]-b2[0], c[1]-b2[1], c[2]-b2[2]];
    const d = v1[0]*v2[0]+v1[1]*v2[1]+v1[2]*v2[2];
    const n = Math.hypot(...v1) * Math.hypot(...v2) || 1;
    return +(Math.acos(Math.max(-1, Math.min(1, d / n))) * 180 / Math.PI).toFixed(1);
  };
  const shL = wp(b.armL.shoulder), elL = wp(b.armL.elbow), haL = wp(b.armL.hand), hd = wp(b.racketHead);
  const shR = wp(b.armR.shoulder), elR = wp(b.armR.elbow), haR = wp(b.armR.hand);
  return { shL, elL, haL, hd, shR, elR, haR,
    elbowL: ang(shL, elL, haL), elbowR: ang(shR, elR, haR),
    drop: +(haL[1] - hd[1]).toFixed(3) };
}
"""

# 목표 (월드, root 기준)
T_HAND = (-0.33, 1.06, 0.27)     # 라켓 손목: 명치 앞·몸 앞
T_ELBOW = (-0.44, 1.04, 0.10)    # 팔꿈치: 손보다 낮고 옆·뒤 (전완이 위·앞으로)
T_HEAD = (-0.08, 0.86, 0.55)     # 라켓 헤드: 손목 22cm 아래·앞
T_SHUT = (-0.04, 1.00, 0.42)     # 셔틀 든 손: 면 바로 위


def d(a, b):
    return ((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2) ** 0.5


best = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.goto('http://127.0.0.1:%d/?test=1&nc=126' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(600)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); }")

    def measure(armL, armR):
        st = {'ready': 1, 'crouch': 0.14, 'serveHold': True, 'armTestL': armL, 'armTestR': armR}
        page.evaluate("(o) => window.__SR.poseLab(o, 6)", st)
        return page.evaluate(M)

    # ---- 1단계: 라켓 팔 (sx, sz, ex, wr, roll, sy) ----
    for sx, sz, ex, wr, roll, sy in itertools.product(
            [0.0, 0.15, 0.30, 0.45], [0.15, 0.35, 0.55], [-1.75, -1.55, -1.35, -1.15],
            [0.85, 1.0, 1.15], [-1.55, -1.7, -1.85], [0.0, 0.15, 0.3]):
        m = measure({'sx': sx, 'sz': sz, 'ex': ex, 'wr': wr, 'roll': roll, 'sy': sy, 'yaw': -0.45},
                    {'rx': -0.95, 'rz': -0.55, 're': -0.25})
        cost = d(m['haL'], T_HAND) * 2.6 + d(m['elL'], T_ELBOW) * 1.4 + d(m['hd'], T_HEAD) * 1.8
        cost += abs(m['elbowL'] - 118) / 40.0
        if not (0.98 <= m['haL'][1] <= 1.14): cost += 1.4
        if not (0.92 <= m['elL'][1] <= 1.16): cost += 1.4
        if not (0.84 <= m['hd'][1] <= 0.95): cost += 1.2
        if m['drop'] < 0.16: cost += 1.0
        best.append((cost, sx, sz, ex, wr, roll, sy, m['haL'], m['elL'], m['hd'], m['elbowL'], m['drop']))
    best.sort(key=lambda r: r[0])
    print('=== 1단계 상위 6 (라켓 팔) ===')
    for r in best[:6]:
        print(' cost %.2f  sx %.2f sz %.2f ex %.2f wr %.2f roll %.2f sy %.2f  hand %s elbow %s head %s  flex %.0f° drop %.2f'
              % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11]))

    b0 = best[0]
    # ---- 2단계: 1단계 최적값 주변 정련 ----
    best2 = []
    for sx, sz, ex, wr, roll, sy in itertools.product(
            [b0[1] - 0.1, b0[1], b0[1] + 0.1], [b0[2] - 0.12, b0[2], b0[2] + 0.12],
            [b0[3] - 0.2, b0[3], b0[3] + 0.2], [b0[4] - 0.1, b0[4], b0[4] + 0.1],
            [b0[5] - 0.15, b0[5], b0[5] + 0.15], [b0[6] - 0.1, b0[6], b0[6] + 0.1]):
        m = measure({'sx': sx, 'sz': sz, 'ex': ex, 'wr': wr, 'roll': roll, 'sy': sy, 'yaw': -0.45},
                    {'rx': -0.95, 'rz': -0.55, 're': -0.25})
        cost = d(m['haL'], T_HAND) * 2.6 + d(m['elL'], T_ELBOW) * 1.4 + d(m['hd'], T_HEAD) * 1.8
        cost += abs(m['elbowL'] - 118) / 40.0
        if not (0.98 <= m['haL'][1] <= 1.14): cost += 1.4
        if not (0.92 <= m['elL'][1] <= 1.16): cost += 1.4
        if not (0.84 <= m['hd'][1] <= 0.95): cost += 1.2
        if m['drop'] < 0.16: cost += 1.0
        best2.append((cost, sx, sz, ex, wr, roll, sy, m['haL'], m['elL'], m['hd'], m['elbowL'], m['drop']))
    best2.sort(key=lambda r: r[0])
    print('=== 2단계 상위 4 ===')
    for r in best2[:4]:
        print(' cost %.2f  sx %.2f sz %.2f ex %.2f wr %.2f roll %.2f sy %.2f  hand %s elbow %s head %s  flex %.0f° drop %.2f'
              % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11]))

    b = best2[0]
    # ---- 3단계: 셔틀 팔 (rx, rz, re) — 라켓 손 높이에 맞춰 자연스러운 삼각 ----
    best3 = []
    for rx, rz, re in itertools.product([-1.15, -1.05, -0.95, -0.85, -0.75], [-0.35, -0.5, -0.65, -0.8], [-0.15, -0.35, -0.55, -0.75]):
        m = measure({'sx': b[1], 'sz': b[2], 'ex': b[3], 'wr': b[4], 'roll': b[5], 'sy': b[6], 'yaw': -0.45},
                    {'rx': rx, 'rz': rz, 're': re})
        cost = d(m['haR'], T_SHUT) * 2.4 + abs(m['haR'][1] - m['haL'][1]) * 1.2 + abs(m['elbowR'] - m['elbowL']) / 40.0
        best3.append((cost, rx, rz, re, m['haR'], m['haL'], m['elbowR'], m['elbowL']))
    best3.sort(key=lambda r: r[0])
    print('=== 셔틀 팔 상위 4 ===')
    for r in best3[:4]:
        print(' cost %.2f  rx %.2f rz %.2f re %.2f  shuttleHand %s racketHand %s  flexR %.0f° flexL %.0f°'
              % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]))
    ctx.close()
    browser.close()
