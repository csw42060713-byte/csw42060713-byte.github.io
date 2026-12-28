# -*- coding: utf-8 -*-
"""v1.28.56 — 사이드 수비 자세 트리거 점검 + 3인칭 캡처 (v12856-side-defense-check.png). 자세 수치는 변경하지 않음."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9393
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12856' % PORT
OUT = '/workspace/downloads'

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='side')
    r0 = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4);
      S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.setupRally({ x: 0.42, y: 2.35, z: -1.05, vx: 0.9, vy: -2.4, vz: -5.2, from: 'ai', shots: 2, px: -0.05, pz: -3.3 });
      G.lastShotType = 'smash'; G.lastShotBy = 'ai';
      const out = [];
      for (let i = 0; i < 27; i++) {
        S.tick(1 / 60);
        const st = S.state();
        if (i % 3 === 0 || i > 22) out.push({ f: i, ph: st.phase, df: st.defend, dk: st.defendK, sdfT: +(S.P.sideDefPose || 0).toFixed(2), dirT: S.P.sideDefDirPose | 0,
          sd: +(S.body().sideDef || 0).toFixed(2), sdd: +(S.body().sideDefDir || 0).toFixed(2), shx: +G.sh.x.toFixed(2), shz: +G.sh.z.toFixed(2), shy: +G.sh.y.toFixed(2), land: !!G.sh.landed });
      }
      S.render();
      return out; }""")
    for f in r0:
        print(f)
    pg.wait_for_timeout(60)
    pg.screenshot(path=OUT + '/v12856-side-defense-check.png')
    print('errs', errs[:5])
    br.close()
