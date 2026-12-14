"""v1.26 화면 점검 — 메뉴·성장·설정·훈련장·결과·온라인·인게임 (390/320)"""
import http.server
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9098
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'probe'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

EXT = ('supabase.co', 'google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
errors = []


def shot(page, name):
    page.screenshot(path=os.path.join(OUT, '%s-%s.png' % (TAG, name)))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for w, h in ((390, 844), (320, 568)):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if w == 390 else 1,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        page.on('console', lambda m: errors.append('console.error: ' + m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        page.goto('http://127.0.0.1:%d/?test=1&nc=126' % PORT, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        page.wait_for_timeout(1200)
        page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
        page.evaluate("() => window.__SR.step(0.5)")
        shot(page, 'menu-%d' % w)
        if w == 320:
            page.evaluate("() => document.querySelector('#train-open').click()")
            page.wait_for_timeout(300)
            shot(page, 'train-%d' % w)
            page.evaluate("() => document.querySelector('#tr-close').click()")
            page.evaluate("() => { window.__SR.start({ diff: 'pro', view: '3p' }); window.__SR.step(1.4); }")
            shot(page, 'match-%d' % w)
            ctx.close()
            continue
        # 경기 설정
        page.evaluate("() => document.querySelector('#m-settings').click()")
        page.wait_for_timeout(300)
        shot(page, 'setup-390')
        page.evaluate("() => document.querySelector('#setup-close').click()")
        # 훈련장
        page.evaluate("() => { window.__SR.coin(2000); document.querySelector('#train-open').click(); }")
        page.wait_for_timeout(300)
        shot(page, 'train-390')
        page.evaluate("() => document.querySelector('#tr-list .tr-course').click()")
        page.wait_for_timeout(600)
        page.evaluate("() => window.__SR.step(1.2)")
        shot(page, 'train-hud-390')
        print('train state:', page.evaluate("() => window.__SR.trainState()"))
        page.evaluate("() => window.__SR.trainEnd('clear')")
        page.wait_for_timeout(400)
        shot(page, 'train-end-390')
        page.evaluate("() => document.querySelector('#te-menu').click()")
        page.wait_for_timeout(400)
        # 결과 화면
        page.evaluate("() => { window.__SR.start({ diff: 'elite', view: '3p' }); window.__SR.step(1.0); }")
        page.evaluate("() => { for (let i = 0; i < 3; i++) { window.__SR.award('me', 'IN'); window.__SR.step(2.2); } window.__SR.end(); }")
        page.wait_for_timeout(800)
        shot(page, 'result-390')
        page.evaluate("() => document.querySelector('#to-menu-btn').click()")
        page.wait_for_timeout(400)
        # 온라인 로비
        page.evaluate("() => document.querySelector('#online-duel-btn').click()")
        page.wait_for_timeout(500)
        shot(page, 'online-390')
        page.evaluate("() => document.querySelector('#oc-close').click()")
        # 인게임 1인칭 + 임팩트
        page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '1p' }); window.__SR.testServe(); window.__SR.step(1.8); }")
        shot(page, '1p-390')
        page.evaluate("() => { window.__SR.setupRally({ x: 0.3, y: 2.4, z: -1.2, vy: -2, vz: -4 }); window.__SR.gesture('down', 0.9, {}); window.__SR.step(0.25); }")
        shot(page, 'impact-390')
        print('errors:', errors[:8])
        ctx.close()
    browser.close()
