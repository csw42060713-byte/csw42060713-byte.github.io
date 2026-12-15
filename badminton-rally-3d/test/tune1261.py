"""초보 셔틀 속도 튜닝 측정 — 배율별 비행 시간·네트→착지 시간·도달 속도 비교

  python3 test/tune1261.py
"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9119
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

BOT = r"""
async (cfg) => {
  const S = window.__SR, G = S.G;
  const C = await import('./js/config.js?v=1.26.1');
  C.DIFF.rookie.shuttle = cfg.mul; C.DIFF.rookie.tempo = cfg.tempo;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  S.start({ diff: 'rookie', mode: 21, view: '3p' });
  const recs = [];
  let cur = null, last = null, guard = 0;
  const frames = 2400;   // 40초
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
        S.swing({ type: hi > 2.15 ? 'clear' : (hi > 2.0 ? 'smash' : (hi > 1.3 ? 'drive' : 'lift')), power: 0.7, aim: 0 });
      }
    }
    if (G.lastHit === 'ai' && last !== 'ai' && G.sh.z > -0.2) {   // AI 코트에서 출발한 타구만
      cur = { t0: G.now, kind: G.lastShotType || G.lastShotKind, tNet: null, tLand: null,
              peak: G.sh.y, v0: Math.hypot(G.sh.vx, G.sh.vy, G.sh.vz), vLand: null, yLand: null };
      recs.push(cur);
    }
    last = G.lastHit;
    if (cur) {
      const sh = G.sh;
      cur.peak = Math.max(cur.peak, sh.y);
      if (cur.tNet == null && sh.z < 0) cur.tNet = G.now - cur.t0;
      if (cur.tLand == null && (sh.landed || sh.y <= 0.02)) {
        cur.tLand = G.now - cur.t0;
        cur.vLand = Math.hypot(sh.vx, sh.vy, sh.vz);
      }
    }
    S.tick(1 / 60);
    if (G.pause) G.pause = false;
  }
  const done = recs.filter(r => r.tLand != null);
  const avg = (a) => a.length ? +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2) : null;
  return {
    mul: cfg.mul, tempo: cfg.tempo, n: done.length,
    flight: avg(done.map(r => r.tLand)),
    netToLand: avg(done.filter(r => r.tNet != null).map(r => r.tLand - r.tNet)),
    peak: avg(done.map(r => r.peak)),
    v0: avg(done.map(r => r.v0)),
    vLand: avg(done.map(r => r.vLand)),
    minFlight: done.length ? +Math.min(...done.map(r => r.tLand)).toFixed(2) : null,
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
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(700)
    for cfg in [{'mul': 1.0, 'tempo': 1.0}, {'mul': 1.0, 'tempo': 0.82}]:
        out = page.evaluate(BOT, cfg)
        print(json.dumps(out, ensure_ascii=False))
    ctx.close(); browser.close()
