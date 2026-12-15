"""v1.26.1 성능 측정 — 드로우콜·삼각형·프레임 시간(수평 시야 vs 천장 올려보기)

  python3 test/perf1261.py <root> <label>
"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/badminton-rally-3d/badminton-rally-3d'
LABEL = sys.argv[2] if len(sys.argv) > 2 else 'now'
PORT = 9110
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

MEASURE = r"""
async (mode) => {
  const S = window.__SR;
  const sample = () => ({ calls: S.perf().calls, tris: S.perf().tris, geoms: S.perf().geoms, tex: S.perf().tex });
  // rAF 프레임 시간 60프레임 수집
  const times = [];
  await new Promise((res) => {
    let last = performance.now(), n = 0;
    const tick = () => {
      const now = performance.now();
      times.push(now - last); last = now;
      if (++n >= 90) return res();
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
  const sorted = times.slice(10).sort((a, b) => a - b);
  const avg = sorted.reduce((a, b) => a + b, 0) / sorted.length;
  const p95 = sorted[Math.floor(sorted.length * 0.95)];
  const dpr = S.pace().dpr;
  return { mode, ...sample(), avgMs: +avg.toFixed(2), p95: +p95.toFixed(2), fps: +(1000 / avg).toFixed(1), dpr, frameMs: S.pace().frameMs };
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(700)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.G.phase = 'rally'; }")
    page.wait_for_timeout(600)
    out = []
    out.append(page.evaluate(MEASURE, '3p-기본'))
    # 천장 쪽으로 올려보기(하이클리어 시점)
    page.evaluate("() => { const S = window.__SR; S.G.camTune = { h: 3.6, d: 6.6, pitch: 0.28, look: 10.8, fov: 70, off: -0.45 }; }")
    page.wait_for_timeout(500)
    out.append(page.evaluate(MEASURE, '3p-올려보기'))
    # 1인칭
    page.evaluate("() => { window.__SR.G.camTune = null; window.__SR.G.view = '1p'; }")
    page.wait_for_timeout(500)
    out.append(page.evaluate(MEASURE, '1p'))
    print(json.dumps({'label': LABEL, 'rows': out, 'errors': errs[:3]}, ensure_ascii=False))
    ctx.close(); browser.close()
