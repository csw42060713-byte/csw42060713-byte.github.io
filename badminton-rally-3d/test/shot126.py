"""라켓 3D 디테일 · 타구 임팩트 캡처 (v1.26)"""
import http.server
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9095
OUT = '/workspace/downloads'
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
    page.goto('http://127.0.0.1:%d/?test=1&nc=126' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(800)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '1p' }); window.__SR.testServe(); window.__SR.step(1.0); }")
    print('detail:', page.evaluate("() => window.__SR.racketDetail()"))
    page.screenshot(path=os.path.join(OUT, 'v126-racket-1p-idle.png'))
    # 라켓 근접 촬영
    page.evaluate("""() => {
      const S = window.__SR, T = window.THREE, r = S.rig || null;
      const cam = S.body().root.parent.children.find(o => o.isCamera);
      return null;
    }""")
    # 스매시 임팩트 순간
    page.evaluate("""() => {
      const S = window.__SR;
      S.setupRally({ x: 0.15, y: 1.92, z: -1.62, vx: 0, vy: -2.2, vz: -3.4, px: 0.15, pz: -2.9 });
      S.gesture('down', 0.92, {});
      const h0 = S.state().hits || 0;
      for (let i = 0; i < 24; i++) { S.tick(1 / 120); if ((S.state().hits || 0) > h0) break; }
      S.tick(1 / 60);
      S.render();
    }""")
    print('impact:', page.evaluate("() => window.__SR.impact()"))
    page.screenshot(path=os.path.join(OUT, 'v126-impact-smash.png'))
    page.evaluate("() => { window.__SR.setupRally({ x: 0.1, y: 1.4, z: -2.2, vx: 0, vy: 1.2, vz: -2.4 }); window.__SR.gesture('up', 0.3, {}); window.__SR.step(0.26); }")
    print('impact soft:', page.evaluate("() => window.__SR.impact()"))
    page.screenshot(path=os.path.join(OUT, 'v126-impact-drop.png'))
    # 3인칭에서 라켓 확대 (내 캐릭터 + 라켓)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.poseLab({ speed: 0, ready: 1, crouch: 0.2 }, 40); }")
    page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x - 0.2, 1.45, P.z - 2.6, P.x + 0.1, 1.0, P.z, 26); }")
    page.screenshot(path=os.path.join(OUT, 'v126-racket-3p-close.png'))
    print('errors:', errs[:5])
    ctx.close()
    browser.close()
