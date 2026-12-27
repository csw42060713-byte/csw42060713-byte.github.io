# -*- coding: utf-8 -*-
"""v1.28.48 체육관·관중·조명 디테일 비교 캡처 + 성능 지표 (before/after 공용).

  python3 test/_arena12841.py before|after
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'
PORT = 9454 if TAG == 'before' else 9455
OUT = P.ROOT + '/downloads'

SHOTS = [
    ('3p', None),
    ('far', (0, 3.1, -2.0, 0, 3.2, 12, 58)),
    ('side', (0.6, 1.25, 1.2, 3.7, 0.75, 4.4, 50)),
    ('ceil', (0, 2.0, -5.6, 0, 10.6, 8.4, 68)),
    ('crowd', (-1.0, 2.2, 2.0, -6.5, 1.6, 1.0, 52)),
]

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=arena41%s' % (PORT, TAG), errs=errs)
    pg.evaluate("""() => { const S = window.__SR;
      S.setTier(4);                                  // 체전 결승(관중 150+70 · 골드 트림)
      S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      document.querySelectorAll('#hud,.hud,#stick,#serve-ui,.serve-ui,#hint,#topbar,.topbar,.chips,#chips,.toast,.callout').forEach(e => { if (e) e.style.display = 'none'; });
    }""")
    pg.wait_for_timeout(200)
    # 3p 랠리 정지 장면(셔틀 공중 · AI 대기)
    pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.setupRally({ x: 0.5, y: 2.7, z: -1.3, vx: 0.4, vy: -2.6, vz: -3.4, from: 'ai', shots: 4, px: 0.2, pz: -2.7 });
      S.opp().z = 3.2; S.opp().athlete.root.position.set(S.opp().x, 0, 3.2);
      for (let i = 0; i < 7; i++) S.tick(1 / 60);
      S.render();
    }""")
    pg.wait_for_timeout(120)
    shots = {}
    for name, cam in SHOTS:
        if cam:
            pg.evaluate("(c) => { window.__SR.camAt(c[0], c[1], c[2], c[3], c[4], c[5], c[6]); }", list(cam))
        else:
            pg.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.05); }")
            pg.evaluate("""() => { const S = window.__SR;
              S.setupRally({ x: 0.5, y: 2.7, z: -1.3, vx: 0.4, vy: -2.6, vz: -3.4, from: 'ai', shots: 4, px: 0.2, pz: -2.7 });
              S.opp().z = 3.2; S.opp().x = -0.4; S.opp().athlete.root.position.set(-0.4, 0, 3.2);
              for (let i = 0; i < 7; i++) S.tick(1 / 60);
              S.render(); }""")
        pg.wait_for_timeout(100)
        fn = OUT + '/v12841-%s-%s.png' % (TAG, name)
        pg.screenshot(path=fn)
        shots[name] = fn
    perf = pg.evaluate("""() => { const S = window.__SR;
      S.start({ diff: 'mid', view: '3p' }); S.step(0.2);
      const p0 = S.perf();
      const t0 = performance.now(); for (let i = 0; i < 40; i++) S.render(); const renderMs = (performance.now() - t0) / 40;
      const t1 = performance.now(); for (let i = 0; i < 120; i++) S.tick(1 / 60); const tickMs = (performance.now() - t1) / 120;
      S.step(0.1);
      return { calls: p0.calls, tris: p0.tris, geoms: p0.geoms, tex: p0.tex, renderMs: +renderMs.toFixed(2), tickMs: +tickMs.toFixed(2) };
    }""")
    out = {'tag': TAG, 'shots': shots, 'perf': perf, 'errs': errs[:3]}
    open(OUT + '/v12841-perf-%s.json' % TAG, 'w').write(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False))
    b.close()
