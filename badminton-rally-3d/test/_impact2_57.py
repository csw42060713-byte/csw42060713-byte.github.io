import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9481)
OUT = '/workspace/work/scratch57/ui57'
with sync_playwright() as p:
    br = P.launch(p); errs = []
    pg = P.page(br, 'http://127.0.0.1:9481/?test=1&nc=imp2', 390, 844, errs, tag='i')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    for eff, tag in (('goldbolt', 'gold'), ('prism', 'prism'), ('riptide', 'cyan'), ('void', 'void')):
        pg.evaluate("""(eff) => { const S = window.__SR, G = S.G;
          S.toMenu(); S.step(0.2); S.save.racket.effect = eff; S.applyRacket();
          S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
          S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
          S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
          S.gesture('down', 0.92, {});
          for (let i = 0; i < 80 && !(G.matchStats.hits >= 1); i++) S.step(1 / 120);
          window.__HIT = true; }""", eff)
        for dt in (0.05, 0.09, 0.14):
            r = pg.evaluate("""(dt) => { const S = window.__SR; S.step(dt); return { imp: S.impact(), calls: S.info().calls }; }""", dt)
            pg.screenshot(path=OUT + '/imp2-%s-%d.png' % (tag, int(dt * 1000)))
            print(eff, dt, 'ring3', r['imp']['ring3'], 'core', r['imp']['core'], 'glow', r['imp']['glowColor'], round(r['imp']['glowOpacity'], 2), 'calls', r['calls'])
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); }")
    print('errs', errs[:5])
    br.close()
