# -*- coding: utf-8 -*-
"""v1.28.42 홍보 캡처 — HUD 포함 3p·1p 랠리 장면, 득점 환호 순간, 메뉴."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9470
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=promo42' % PORT, errs=errs)
    out = {}
    # 1) 3인칭 랠리 (체전 결승 · HUD)
    pg.evaluate("""() => { const S = window.__SR;
      S.setTier(4); S.start({ diff: 'elite', view: '3p' }); S.step(0.4);
      S.setupRally({ x: 0.6, y: 2.5, z: -2.6, vx: 0.5, vy: -2.2, vz: -4.2, from: 'ai', shots: 5, px: 0.1, pz: -3.2 });
      S.opp().x = -0.5; S.opp().z = 3.2; S.opp().athlete.root.position.set(-0.5, 0, 3.2);
      for (let i = 0; i < 9; i++) S.tick(1 / 60); S.render(); }""")
    pg.wait_for_timeout(150)
    fn = OUT + '/v12842-promo-3p.png'; pg.screenshot(path=fn); out['3p'] = fn
    # 2) 1인칭 랠리
    pg.evaluate("""() => { const S = window.__SR;
      S.start({ diff: 'elite', view: '1p' }); S.step(0.4);
      S.setupRally({ x: 0.5, y: 2.4, z: -2.8, vx: 0.4, vy: -2.0, vz: -4.0, from: 'ai', shots: 5, px: 0.1, pz: -3.2 });
      for (let i = 0; i < 8; i++) S.tick(1 / 60); S.render(); }""")
    pg.wait_for_timeout(150)
    fn = OUT + '/v12842-promo-1p.png'; pg.screenshot(path=fn); out['1p'] = fn
    # 3) 득점 순간 — 전자 점수판 1:0 + 관중 환호
    pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.start({ diff: 'elite', view: '3p' }); S.step(0.3);
      G.phase = 'rally'; G.rallyShots = 9; S.award('me', 'IN');
      for (let i = 0; i < 8; i++) S.tick(1 / 60); S.render(); }""")
    pg.wait_for_timeout(150)
    fn = OUT + '/v12842-promo-cheer.png'; pg.screenshot(path=fn); out['cheer'] = fn
    # 4) 메뉴
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.render(); }")
    pg.wait_for_timeout(200)
    fn = OUT + '/v12842-promo-menu.png'; pg.screenshot(path=fn); out['menu'] = fn
    print(json.dumps({'shots': out, 'errs': errs[:3]}, ensure_ascii=False))
    b.close()
