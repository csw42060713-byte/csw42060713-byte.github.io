# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9480)
OUT = '/workspace/work/scratch57/ui57'
with sync_playwright() as p:
    br = P.launch(p); errs = []
    pg = P.page(br, 'http://127.0.0.1:9480/?test=1&nc=imp', 390, 844, errs, tag='i')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    for eff, tag in (('goldbolt', 'gold'), ('prism', 'prism'), ('riptide', 'cyan'), ('void', 'void'), ('wind', 'emerald'), ('celestial', 'celest')):
        r = pg.evaluate("""(eff) => { const S = window.__SR, G = S.G;
          S.toMenu(); S.step(0.2); S.save.racket.effect = eff; S.applyRacket();
          S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
          S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
          S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
          S.gesture('down', 0.92, {});
          let hit = false;
          for (let i = 0; i < 60 && !hit; i++) { S.step(1 / 120); hit = G.matchStats.hits >= 1; }
          const i0 = S.impact();
          S.step(0.05);
          const i1 = S.impact(); const f1 = S.fxInfo(); const info = S.info();
          return { eff, hits: G.matchStats.hits, atHit: i0, after05: i1, fx: f1, calls: info.calls }; }""", eff)
        print(json.dumps(r, ensure_ascii=False))
        if tag in ('gold', 'prism', 'cyan'):
            pg.wait_for_timeout(20)
            pg.screenshot(path=OUT + '/impact-%s.png' % tag)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); }")
    print('errs', errs[:5])
    br.close()
