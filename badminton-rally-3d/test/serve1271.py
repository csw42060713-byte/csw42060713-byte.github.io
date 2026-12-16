"""v1.27.1 서브 구역 검증 — 내 서브 20회 + AI 서브 20회 전부 유효 대각 단식 서비스 박스 안 착지

  python3 test/serve1271.py [--live]

각 시도마다 점수(짝/홀)를 바꿔 서비스 코트(오른쪽/왼쪽)와 서버를 바꿔 가며,
실제 서브 버튼 클릭(내 서브)·AI 서브 실행 후 게임과 같은 1/120 고정 스텝 물리로
착지점을 계산해 serveLandingFault(x, z, server)가 null인지, 박스 안쪽 여유가 있는지 확인합니다.
"""
import argparse
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9131
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1271&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1271' % PORT

SCORES = [(0, 0), (1, 0), (0, 1), (1, 1), (4, 3), (7, 8), (10, 10), (19, 19), (29, 29), (2, 5)]

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    errs = []
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(BASE, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(600)
    page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); }")
    page.wait_for_timeout(200)

    result = page.evaluate("""(scores) => {
      const S = window.__SR, G = S.G;
      const lim = S.serveBoxLim();
      const trials = [];
      const runTrial = (server, idx, diff) => {
        const sc = scores[idx % scores.length];
        S.score(sc[0], sc[1]);
        S.setDiff(diff || 'mid');
        S.testServe(server);
        // 서브 준비 동안 리시버가 자리로 이동하게 잠시 진행
        if (server === 'me') {
          S.step(1.4);
          const btn = document.querySelector(idx % 2 === 0 ? '#serve-short' : '#serve-long');
          const kind = idx % 2 === 0 ? 'short' : 'long';
          // 서버 위치·리시버 위치(서브 시작 순간)
          const pos = { px: +S.state().p.x.toFixed(2), pz: +S.state().p.z.toFixed(2), ax: +S.state().aiPos.x.toFixed(2), az: +S.state().aiPos.z.toFixed(2) };
          const bounds = S.bounds();
          btn.click();
          const s = G.sh;
          const from = { x: s.x, y: s.y, z: s.z };
          const vel = { vx: s.vx, vy: s.vy, vz: s.vz };
          const r = S.phys.settleShot(from, vel, { dt: 1 / 120, maxT: 8 });
          const xSign = -G.match.serveCourtSign(server);
          const zSign = server === 'me' ? 1 : -1;
          const code = G.match.serveLandingFault(r.landX, r.landZ, server);
          const ax = r.landX * xSign, az = r.landZ * zSign;
          const margin = Math.min(ax - lim.xMin, lim.xMax - ax, az - lim.zMin, lim.zMax - az);
          const rOk = r.landed && !r.hitNet && !r.tape;
          // 리시버(AI)가 같은 서비스 박스 안에 있는지 (박스 안 0.35m 여유까지 허용)
          const rx = pos.ax * xSign, rz = pos.az * zSign;
          const recvIn = rx > 0 && rx < lim.xMax + 0.35 && rz > lim.zMin - 0.35 && rz < lim.zMax + 0.35;
          trials.push({ server, diff: diff || 'mid', kind, score: sc, targetSign: G.match.serveTargetSign(),
            pos, bounds, land: { x: +r.landX.toFixed(3), z: +r.landZ.toFixed(3) }, code, margin: +margin.toFixed(3), clean: rOk, recvIn,
            apex: +r.apex.toFixed(2), ok: rOk && code === null && margin >= 0.05 && recvIn });
        } else {
          // AI 서브: serveDelay 가 끝나 공이 떠오를 때까지 실제 스텝
          // 내 위치·이동 경계는 서브 대기(phase==='serve') 중 값으로 읽습니다
          const pos = { px: +S.state().p.x.toFixed(2), pz: +S.state().p.z.toFixed(2) };
          const bounds = S.bounds();
          let guard = 0;
          while (G.phase === 'serve' && guard < 320) { S.step(1 / 60); guard++; }
          if (G.phase !== 'rally') { trials.push({ server, ok: false, why: 'no_serve', phase: G.phase }); return; }
          const s = G.sh;
          const r = S.phys.settleShot({ x: s.x, y: s.y, z: s.z }, { vx: s.vx, vy: s.vy, vz: s.vz }, { dt: 1 / 120, maxT: 8 });
          const xSign = -G.match.serveCourtSign(server);
          const zSign = -1;
          const code = G.match.serveLandingFault(r.landX, r.landZ, server);
          const ax = r.landX * xSign, az = r.landZ * zSign;
          const margin = Math.min(ax - lim.xMin, lim.xMax - ax, az - lim.zMin, lim.zMax - az);
          const rOk = r.landed && !r.hitNet && !r.tape;
          // 내 위치(리시버)가 박스 안 + 이동 경계도 박스 안인지
          const px = pos.px * xSign, pz = pos.pz * zSign;
          const recvIn = px > 0 && px < lim.xMax && pz > lim.zMin && pz < lim.zMax
            && bounds.minX * xSign >= lim.xMin - 0.01 && bounds.maxX * xSign <= lim.xMax + 0.01
            && -bounds.minZ >= lim.zMin - 0.01 && -bounds.maxZ <= lim.zMax + 0.01;
          trials.push({ server, diff: diff || 'mid', kind: (Math.abs(r.landZ) < 3.2 ? 'short' : 'long'), score: sc, targetSign: G.match.serveTargetSign(),
            pos, bounds, land: { x: +r.landX.toFixed(3), z: +r.landZ.toFixed(3) }, code, margin: +margin.toFixed(3), clean: rOk, recvIn,
            apex: +r.apex.toFixed(2), ok: rOk && code === null && margin >= 0.05 && recvIn });
        }
      };
      for (let i = 0; i < 20; i++) runTrial('me', i, 'mid');
      for (let i = 0; i < 20; i++) runTrial('ai', i, i < 10 ? 'rookie' : (i < 16 ? 'mid' : 'hard'));
      return trials;
    }""", SCORES)

    me = [t for t in result if t['server'] == 'me']
    ai = [t for t in result if t['server'] == 'ai']
    ok_me = sum(1 for t in me if t['ok'])
    ok_ai = sum(1 for t in ai if t['ok'])
    print('ME serve  %d/20 ok' % ok_me, 'maxZ/minZ', max(t['land']['z'] for t in me), min(t['land']['z'] for t in me),
          'x-range', min(t['land']['x'] for t in me), max(t['land']['x'] for t in me),
          'min margin', min(t['margin'] for t in me))
    print('AI serve  %d/20 ok' % ok_ai, 'z-range', min(t['land']['z'] for t in ai), max(t['land']['z'] for t in ai),
          'x-range', min(t['land']['x'] for t in ai), max(t['land']['x'] for t in ai),
          'min margin', min(t['margin'] for t in ai))
    for t in result:
        if not t['ok']:
            print('FAIL', json.dumps(t, ensure_ascii=False))
    print('errors', errs[:5])
    checks = [
        ('1 나 서브 20/20 유효 대각 서비스 박스 안', ok_me == 20, {'ok': ok_me}),
        ('2 AI 서브 20/20 유효 대각 서비스 박스 안', ok_ai == 20, {'ok': ok_ai}),
        ('3 콘솔·페이지 오류 0', len(errs) == 0, errs[:3]),
    ]
    for name, ok, d in checks:
        print(('PASS ' if ok else 'FAIL ') + name + ' ' + json.dumps(d, ensure_ascii=False))
    json.dump({'result': result, 'errors': errs}, open(os.path.join(ROOT, 'serve1271.json'), 'w'), ensure_ascii=False)
    ctx.close()
    browser.close()
    raise SystemExit(0 if all(c[1] for c in checks) else 1)
