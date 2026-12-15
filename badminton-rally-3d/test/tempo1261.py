"""tempo(초보 셔틀 시간 배율) 검증 — 같은 궤적으로 착지까지 걸리는 시간 비교"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9121
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

RUN = r"""
async (tempo) => {
  const S = window.__SR, G = S.G;
  const C = await import('./js/config.js?v=1.26.1');
  C.DIFF.rookie.tempo = tempo;
  S.start({ diff: 'rookie', view: '3p' });
  G.phase = 'rally';
  const sh = G.sh;
  sh.x = 0.3; sh.y = 2.4; sh.z = 4.6; sh.vx = -0.2; sh.vy = 14.2; sh.vz = -8.6;
  sh.landed = false; sh.net = false; sh.caught = false; sh.serveHold = false; sh.ceiling = false;
  S.G.shAcc = 0;
  let t = 0, peak = sh.y, frames = 0;
  while (!sh.landed && frames < 1200) {
    S.step(1 / 60); frames++;
    t += 1 / 60;
    peak = Math.max(peak, sh.y);
  }
  return { tempo, frames, flight: +t.toFixed(2), peak: +peak.toFixed(2), landZ: +sh.z.toFixed(2) };
}
"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(600)
    for tp in [1.0, 0.82]:
        print(json.dumps(page.evaluate(RUN, tp), ensure_ascii=False))
    print(json.dumps({'errors': errs[:3]}, ensure_ascii=False))
    ctx.close(); b.close()
