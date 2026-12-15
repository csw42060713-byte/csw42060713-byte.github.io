"""초보 체감 속도 측정 v2 — 자동 플레이 봇으로 AI 타구의 비행 시간·도달 시간 측정

  python3 test/pace1261.py rookie [초]
"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9118
DIFF = sys.argv[1] if len(sys.argv) > 1 else 'rookie'
SECS = float(sys.argv[2]) if len(sys.argv) > 2 else 40
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

BOT = r"""
([diffKey, secs]) => {
  const S = window.__SR, G = S.G;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  S.start({ diff: diffKey, mode: 21, view: '3p' });
  const shots = [];
  let cur = null, last = null, guard = 0;
  const frames = Math.round(secs * 60);
  let lastHitType = null;
  for (let i = 0; i < frames; i++) {
    guard++;
    if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
      if ((guard % 20) === 0) { try { S.serve((guard % 40 === 0) ? 'long' : 'short'); } catch (e) {} }
    }
    if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
      const sh = G.sh;
      const gd = S.guide();
      if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x + 0.05, -2.9, 2.9), clamp(gd.z - 0.55, -6.2, -1.15));
      const rr = S.reach();
      const pre = rr && (rr.ok || (rr.hd <= rr.reach + 1.1 && rr.dy < 1.0 && sh.z < 0.0));
      if (pre && !S.body().swingState && sh.y > 0.26) {
        const hi = sh.y;
        const type = hi > 2.15 ? 'clear' : (hi > 2.0 ? 'smash' : (hi > 1.3 ? 'drive' : 'lift'));
        S.swing({ type, power: hi > 2.0 ? 0.8 : 0.62, aim: 0 });
      }
    }
    // AI 타구 감지 — G.lastHit 가 'ai' 로 바뀐 프레임에서 '남은 비행 시간'(가이드 t)을 기록
    if (G.lastHit === 'ai' && last !== 'ai') {
      const gd = S.guide ? S.guide() : null;
      const sh = G.sh;
      cur = { t0: G.now, kind: G.lastShotType || G.lastShotKind, y0: +sh.y.toFixed(2),
              v0: +Math.hypot(sh.vx, sh.vy, sh.vz).toFixed(1), peak: sh.y,
              flight: gd && gd.t != null ? +gd.t.toFixed(2) : null,
              inCourt: gd ? !!gd.in : null, vNet: null, tDrop: null, tNet: null };
      shots.push(cur);
    }
    last = G.lastHit;
    if (cur && G.sh) {
      const sh2 = G.sh;
      cur.peak = Math.max(cur.peak, sh2.y);
      if (cur.tNet == null && sh2.z < 0) {
        cur.tNet = +(G.now - cur.t0).toFixed(2);
        cur.vNet = +Math.hypot(sh2.vx, sh2.vy, sh2.vz).toFixed(1);
      }
      if (cur.tDrop == null && sh2.z < -0.4 && sh2.y < 1.7 && sh2.vy < 0) {
        cur.tDrop = +((G.now - cur.t0) - (cur.tNet || 0)).toFixed(2);
      }
      if (sh2.landed && cur.tLand == null) cur.tLand = +(G.now - cur.t0).toFixed(2);
    }
    S.tick(1 / 60);
    if (G.pause) G.pause = false;
  }
  if (cur) shots.push(cur);
  const dur = shots.filter(s => s.flight != null).map(s => s.flight);
  const zone = shots.filter(s => s.tLand != null).map(s => s.tLand);
  const avg = (a) => a.length ? +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2) : null;
  return {
    diff: diffKey, shots: shots.length,
    kinds: shots.map(s => s.kind).slice(0, 10),
    avgFlight: avg(dur), minFlight: dur.length ? Math.min(...dur) : null,
    avgToLand: avg(zone), minToLand: zone.length ? Math.min(...zone) : null,
    peakAvg: avg(shots.map(s => +s.peak.toFixed(1))), v0Avg: avg(shots.map(s => s.v0)),
    vNetAvg: avg(shots.filter(s => s.vNet != null).map(s => s.vNet)),
    tDropAvg: avg(shots.filter(s => s.tDrop != null).map(s => s.tDrop)),
    tNetAvg: avg(shots.filter(s => s.tNet != null).map(s => s.tNet)),
    sample: shots.slice(0, 6),
  };
}
"""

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
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(700)
    out = page.evaluate(BOT, [DIFF, SECS])
    print(json.dumps({'out': out, 'errors': errs[:3]}, ensure_ascii=False))
    ctx.close(); browser.close()
