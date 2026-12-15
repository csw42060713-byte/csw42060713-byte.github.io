"""v1.26.2 드로우콜 진단 — 스킨별 렌더 콜 수(보이는 묶음만 렌더되는지)"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9120
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1262' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(700)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(2.0); }")
    out = {}
    skins = ('gym', 'beach', 'neon') if page.evaluate("() => !!(window.__SR.courtVis)") else ('gym',)
    for skin in skins:
        if len(skins) > 1:
            page.evaluate("(s) => window.__SR.courtSkin(s)", skin)
        page.evaluate("() => window.__SR.step(0.05)")
        out[skin] = page.evaluate("""() => {
          const S = window.__SR;
          let root = null;
          // 씬에서 court-root 찾기
          const sc = S.scene ? S.scene : null;
          return { perf: S.perf(), vis: S.courtVis ? S.courtVis() : null };
        }""")
    print(json.dumps({'rows': out, 'errors': errs[:4]}, ensure_ascii=False))
    ctx.close(); browser.close()
