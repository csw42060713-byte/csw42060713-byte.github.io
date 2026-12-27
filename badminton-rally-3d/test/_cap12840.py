# -*- coding: utf-8 -*-
"""v1.28.45 AI 대기 베이스 습관 비교 캡처 — 중립 / 드롭 습관(전위) / 클리어 습관(후위)."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9452
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=cap40' % PORT, errs=errs)
    res = {}
    for key, grp, hz in (('neutral', None, 0), ('front', 'drop', -0.36), ('back', 'clear', 0.36)):
        r = pg.evaluate("""(o) => { const S = window.__SR, G = S.G;
          S.start({ diff: 'pro', view: '3p' }); S.testServe('ai');
          document.querySelectorAll('#hud,.hud,#stick,#serve-ui,.serve-ui,#hint').forEach(e => { if (e) e.style.display = 'none'; });
          for (let i = 0; i < 120; i++) {
            if (o.grp) { G.aiHabit = { hist: Array(12).fill(o.grp) }; S.opp().habitZ = o.hz; }
            G.phase = 'serve'; G.match.server = 'ai'; G.serveDelay = 99; S.tick(1 / 60);
          }
          S.render();
          return { ai: S.ai(), phase: G.phase }; }""", {'grp': grp, 'hz': hz})
        pg.wait_for_timeout(120)
        fn = OUT + '/v12840-ai-base-%s.png' % key
        pg.screenshot(path=fn)
        res[key] = {'z': round(r['ai']['z'], 2), 'x': round(r['ai']['x'], 2), 'file': fn}
    print(json.dumps(res, ensure_ascii=False))
    print('ERRS', errs[:3])
    b.close()
