import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9479)
OUT = '/workspace/work/scratch57/ui57'
with sync_playwright() as p:
    br = P.launch(p); errs = []
    pg = P.page(br, 'http://127.0.0.1:9479/?test=1&nc=femv', 390, 844, errs, tag='f')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.evaluate("""() => { const S = window.__SR; S.ui.game.setGender('female'); S.toMenu(); S.step(0.4); document.getElementById('menu').classList.add('hidden');
      document.getElementById('app').classList.remove('menu-on'); document.getElementById('hud').style.opacity = '0'; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.heroCloseup({ d: 1.15, side: 0.45, h: 1.52, ty: 1.30 }); }""")
    pg.wait_for_timeout(150)
    pg.screenshot(path=OUT + '/fem-back343.png')
    pg.evaluate("() => window.__SR.heroCloseup({ d: 0.95, side: 0.95, h: 1.55, ty: 1.35 })")
    pg.wait_for_timeout(120)
    pg.screenshot(path=OUT + '/fem-side.png')
    print('errs', errs[:3])
    br.close()
