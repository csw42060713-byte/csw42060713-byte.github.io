# -*- coding: utf-8 -*-
"""가이드 아크 캡처 프로브 (v1.28.37) — 1인칭/3인칭, ON/OFF."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = P.ROOT + '/downloads'
PORT = 9418

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=arc37' % PORT, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)

    for view in ('3p', '1p'):
        pg.evaluate("""(view) => {
          const S = window.__SR;
          S.start({ diff: 'mid', view: view }); S.step(0.3);
          S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.3, pz: -3.3 });
          S.G.guide.on = true; S.G.guideLive = -1e9;
          let g = 0;
          while (S.G.sh.z >= 0.0 && g < 140) { S.tick(1 / 60); g++; }
          for (let i = 0; i < 12; i++) S.tick(1 / 60);
          document.querySelectorAll('#hud,.hud,.top-actions,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#hint').forEach(e => { if (e) e.style.opacity = e.style.opacity; });
          S.render();
        }""", view)
        r = pg.evaluate("() => ({ g: window.__SR.guide(), a: window.__SR.guideArc(), sh: window.__SR.state().sh })")
        print(view, json.dumps(r, ensure_ascii=False))
        pg.screenshot(path=OUT + '/probe12837-arc-%s-on.png' % view)
        pg.evaluate("() => { const S = window.__SR; S.G.guide.on = false; for (let i = 0; i < 2; i++) S.tick(1 / 60); S.render(); }")
        pg.screenshot(path=OUT + '/probe12837-arc-%s-off.png' % view)
    print('ERRS', errs[:4])
    b.close()
