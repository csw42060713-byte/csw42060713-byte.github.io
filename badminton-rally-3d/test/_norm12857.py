# -*- coding: utf-8 -*-
"""v1.28.57 — 스매시 단계별 라켓 헤드·면 법선 측정."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9463)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9463/?test=1&nc=x', 390, 844, errs, tag='t')
    pg.evaluate("() => { const S = window.__SR; S.start({ view: '3p' }); S.step(0.3); }")
    for pv in [0.30,0.34,0.38,0.44,0.49,0.53,0.57,0.60,0.63,0.66,0.70,0.74,0.80,0.90]:
        r = pg.evaluate("""(pv) => { const S = window.__SR;
          const h = S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 25);
          const b = S.body(); const g = b.racketPivot.children[0];
          g.updateWorldMatrix(true, false);
          const e = g.matrixWorld.elements; const n = [e[8], e[9], e[10]]; const ln = Math.hypot(n[0],n[1],n[2]);
          return { n: n.map(v => +(v/ln).toFixed(2)), head: h.racketHead, hand: h.hand[0], el: h.elbow[0], ex: h.armL.ex, wr: h.armL.wr, torsoY: h.torsoY }; }""", pv)
        print(pv, json.dumps(r))
    br.close()
