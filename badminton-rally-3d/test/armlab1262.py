"""v1.26.2 — 라켓 팔 자세 탐색(arm lab): 목표 라켓 헤드 위치를 만드는 관절값 찾기

  python3 test/armlab1262.py
"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9132
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

SEARCH = r"""
(cfg) => {
  const S = window.__SR;
  const out = [];
  const ax = (a, b, n) => { const r = []; for (let i = 0; i <= n; i++) r.push(a + (b - a) * i / n); return r; };
  const syList = cfg.syList || [cfg.sy];
  for (const sy of syList)
  for (const sx of ax(cfg.sx[0], cfg.sx[1], cfg.sxN || 6))
    for (const ex of ax(cfg.ex[0], cfg.ex[1], cfg.exN || 5))
      for (const wr of ax(cfg.wr[0], cfg.wr[1], cfg.wrN || 5))
        for (const roll of ax(cfg.roll[0], cfg.roll[1], cfg.rollN || 5)) {
          const st = { ready: 1, crouch: 0.24, prep: 1,
            armTestL: { sx, sz: cfg.sz, ex, wr, roll, sy: sy, yaw: cfg.yaw } };
          const o = S.poseLab(st, 2);
          const rh = o.racketHead, hand = o.hand[0];
          const score = (Math.abs(rh[1] - cfg.t.y) ** 2 + Math.abs(rh[2] - cfg.t.z) ** 2
            + 0.6 * Math.abs(rh[0] - cfg.t.x) ** 2 + 0.5 * Math.abs(hand[1] - cfg.t.hy) ** 2);
          out.push({ score: +score.toFixed(4), sy: +sy.toFixed(2), sx: +sx.toFixed(3), ex: +ex.toFixed(3), wr: +wr.toFixed(3), roll: +roll.toFixed(3),
            rh: rh, hand: hand, torsoY: o.torsoY });
        }
  out.sort((a, b) => a.score - b.score);
  return out.slice(0, cfg.top || 4);
}
"""

CEREMONY = {
    'takeback': {'t': {'x': -0.05, 'y': 2.05, 'z': -0.45, 'hy': 1.95}, 'sz': -0.42, 'sy': -0.55, 'yaw': 0.55,
                 'sx': [-3.05, -2.70], 'ex': [-1.60, -0.90], 'wr': [0.9, 1.7], 'roll': [0.2, 0.9]},
    'drop': {'t': {'x': 0.02, 'y': 1.10, 'z': -0.45, 'hy': 1.60}, 'sz': 0.30, 'sy': -0.30, 'yaw': 0.70,
             'sx': [-2.95, -1.90], 'ex': [-2.60, -1.10], 'wr': [0.4, 2.2], 'roll': [-0.6, 1.8], 'wrN': 6, 'rollN': 6, 'exN': 6},
    'impact': {'t': {'x': -0.20, 'y': 2.45, 'z': 0.15, 'hy': 2.30}, 'sz': 0.10, 'sy': 0.10, 'yaw': -0.10,
               'sx': [-3.10, -2.80], 'ex': [-0.30, 0.30], 'wr': [0.3, 1.5], 'roll': [-1.0, 0.5], 'wrN': 6, 'rollN': 6},
    'hairpin': {'t': {'x': -0.05, 'y': 1.05, 'z': 0.62, 'hy': 1.05}, 'sz': -0.05, 'sy': 0.20, 'yaw': 0.30,
                'sx': [-1.30, -0.30], 'ex': [-1.90, -0.80], 'wr': [0.2, 1.6], 'roll': [-0.6, 0.9], 'wrN': 5, 'rollN': 5},
    'lift': {'t': {'x': -0.05, 'y': 1.35, 'z': 0.55, 'hy': 0.80}, 'sz': -0.35, 'sy': 0.15, 'yaw': 0.10,
             'sx': [-1.40, 0.20], 'ex': [-1.20, -0.20], 'wr': [-0.6, 0.8], 'roll': [-1.2, 0.4], 'wrN': 5, 'rollN': 5},
    'follow': {'t': {'x': 0.30, 'y': 1.35, 'z': 0.45, 'hy': 1.40}, 'sz': 0.95, 'sy': 0.60, 'syList': [0.6, 0.9, 1.2, 1.5],
               'yaw': -0.20, 'sx': [-1.70, -0.70], 'ex': [-1.00, -0.10], 'wr': [-0.5, 0.5], 'roll': [-1.1, -0.1], 'wrN': 5, 'rollN': 5},
}

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1262' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(600)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); }")
    res = {}
    for name, cfg in CEREMONY.items():
        cfg = dict(cfg)
        cfg['top'] = 4
        res[name] = page.evaluate(SEARCH, cfg)
    print(json.dumps({'best': res, 'errors': errs[:3]}, ensure_ascii=False, indent=1))
    ctx.close(); browser.close()
