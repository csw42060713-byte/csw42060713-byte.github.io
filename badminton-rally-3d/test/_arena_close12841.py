# -*- coding: utf-8 -*-
"""v1.28.50 클로즈업 캡처 — 전자 점수판 · 네트 메시 · 마루 반사 · 환호하는 관중."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9456
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=close41' % PORT, errs=errs)
    pg.evaluate("""() => { const S = window.__SR;
      S.setTier(4); S.start({ diff: 'mid', view: '3p' }); S.step(0.2);
      document.querySelectorAll('#hud,.hud,#stick,#serve-ui,.serve-ui,#hint,#topbar,.topbar,.chips,#chips,.toast,.callout').forEach(e => { if (e) e.style.display = 'none'; });
      S.setupRally({ x: 0.5, y: 2.1, z: -1.2, vx: 0.2, vy: -1.2, vz: -2.2, from: 'ai', shots: 3, px: 0.2, pz: -2.7 });
      S.opp().z = 3.1; S.opp().athlete.root.position.set(0.3, 0, 3.1);
      for (let i = 0; i < 4; i++) S.tick(1 / 60);
    }""")
    shots = {}
    cams = {
        'scoreboard': (-2.3, 1.55, 5.3, -4.78, 1.62, 7.72, 42),
        'net': (0.0, 1.25, -1.5, 0.0, 0.95, 0.0, 46),
        'floor': (1.6, 1.5, 4.2, 5.2, 0.0, 5.6, 55),
    }
    for name, c in cams.items():
        pg.evaluate("(c) => window.__SR.camAt(c[0], c[1], c[2], c[3], c[4], c[5], c[6])", list(c))
        pg.wait_for_timeout(80)
        fn = OUT + '/v12841-after-%s.png' % name
        pg.screenshot(path=fn); shots[name] = fn
    # 환호 반응: 득점 → cheer 1 → 0.22초 뒤 포즈 갱신 → 관중석 카메라
    ch = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      G.phase = 'rally'; G.rallyShots = 6;
      S.award('me', 'IN');
      const c0 = S.arena.crowd();
      for (let i = 0; i < 9; i++) S.tick(1 / 60);
      const c1 = S.arena.crowd();
      S.camAt(-0.6, 1.9, 2.6, -6.4, 1.7, 1.2, 50);
      return { c0, c1, score: S.arena.score() }; }""")
    pg.wait_for_timeout(80)
    fn = OUT + '/v12841-after-cheer.png'
    pg.screenshot(path=fn); shots['cheer'] = fn
    # 환호 감쇠 확인
    dec = pg.evaluate("""() => { const S = window.__SR; const out = [];
      for (let k = 0; k < 4; k++) { for (let i = 0; i < 30; i++) S.tick(1 / 60); out.push(S.arena.crowd().cheer); }
      return out; }""")
    print(json.dumps({'shots': shots, 'cheer': ch, 'decay': dec, 'errs': errs[:3]}, ensure_ascii=False))
    b.close()
