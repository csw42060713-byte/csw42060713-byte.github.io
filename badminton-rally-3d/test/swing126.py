"""스윙 궤적 스윕 — 구질별 라켓 헤드·손·어깨 높이 (p 0→1)"""
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9093
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

M = r"""
() => {
  const S = window.__SR, b = S.body(), T = window.THREE, R = b.root;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  return { head: wp(b.racketHead), hand: wp(b.armL.hand), sh: wp(b.armL.shoulder), hip: +b.hips.position.y.toFixed(2) };
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.goto('http://127.0.0.1:%d/?test=1&nc=126' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(700)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); }")
    out = {}
    for t in ['clear', 'smash', 'drop', 'hairpin', 'drive', 'lift', 'kill', 'serve']:
        rows = []
        for i in range(0, 21):
            pp = i / 20 * 0.98
            page.evaluate("(o) => window.__SR.poseLab(o, 8)", {'ready': 1, 'crouch': 0.2, 'swing': {'type': t, 'p': pp}})
            m = page.evaluate(M)
            rows.append({'p': round(pp, 2), 'head': m['head'], 'hand': m['hand'], 'sh': m['sh']})
        out[t] = rows
    print(json.dumps(out, ensure_ascii=False))
    ctx.close()
    browser.close()
