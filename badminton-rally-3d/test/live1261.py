"""v1.26.1 라이브 캡처 — 메뉴(390/320) · 인게임 코트 배경 · 셔틀콕 시인성(고공)"""
import json
import os
from playwright.sync_api import sync_playwright

BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1261&test=1'
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for (w, h, label) in [(390, 844, '390'), (320, 568, '320')]:
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(1200)
        print('menu shot', label, flush=True)
        page.screenshot(path=os.path.join(OUT, 'v1261-live-menu-%s.png' % label), timeout=60000, animations='disabled')
        # 인게임 — 랠리 중, 셔틀이 공중에 떠 있는 순간
        info = page.evaluate("""() => {
          const S = window.__SR;
          S.start({ diff: 'mid', view: '3p' });
          const G = S.G;
          for (let i = 0; i < 40; i++) S.step(1 / 60);
          G.phase = 'rally';
          const sh = G.sh;
          sh.x = 0.4; sh.y = 3.2; sh.z = 3.0; sh.vx = -0.2; sh.vy = 3.4; sh.vz = -3.4;
          sh.landed = false; sh.net = false; sh.caught = false; sh.ceiling = false; sh.serveHold = false;
          for (let i = 0; i < 46; i++) S.step(1 / 60);
          return { ball: [+G.sh.y.toFixed(2), +G.sh.z.toFixed(2)], phase: G.phase };
        }""")
        print('ingame shot', label, flush=True)
        page.screenshot(path=os.path.join(OUT, 'v1261-live-ingame-%s.png' % label), timeout=60000, animations='disabled')
        print(label, json.dumps({'info': info, 'errs': errs[:3]}, ensure_ascii=False))
        ctx.close()
    browser.close()
