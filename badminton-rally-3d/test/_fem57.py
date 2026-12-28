# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9478)
OUT = '/workspace/work/scratch57/ui57'
with sync_playwright() as p:
    br = P.launch(p); errs = []
    pg = P.page(br, 'http://127.0.0.1:9478/?test=1&nc=fem', 390, 844, errs, tag='f')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)
    st = pg.evaluate("""() => { const S = window.__SR; const b = S.body();
      return { gender: b.gender, female: b._isFemale, kit: { shirt: b.kitColors.shirt.toString(16), accent: b.kitColors.accent.toString(16), hair: b.kitColors.hair.toString(16) },
        mat: { shirt: b.shirtMat.color.getHexString(), accent: b.accentMat.color.getHexString(), hair: b.hairMat.color.getHexString() },
        vis: { hairG: b.hairG.visible, hairF: b.hairF.visible, pony: b.pony.visible, skirt: b.skirt.visible }, info: S.info() }; }""")
    print('male init', json.dumps(st))
    # 가방 → 여 토글
    pg.evaluate("() => { document.getElementById('bag-tab').click(); }")
    pg.wait_for_timeout(250)
    r = pg.evaluate("""() => { const btns = Array.from(document.querySelectorAll('[data-gender]')); const f = btns.find((x) => x.dataset.gender === 'female'); if (!f) return 'nobtn'; f.click();
      const S = window.__SR; S.step(0.4); const b = S.body();
      let sv = null; try { sv = JSON.parse(localStorage.getItem('courtsmash.save.v1')).playerGender; } catch (e) {}
      return { btns: btns.length, gender: b.gender, save: sv, active: (document.querySelector('.gt-btn.active')||{}).textContent,
        kit: { shirt: b.kitColors.shirt.toString(16), accent: b.kitColors.accent.toString(16), hair: b.kitColors.hair.toString(16) },
        mat: { shirt: b.shirtMat.color.getHexString(), accent: b.accentMat.color.getHexString(), hair: b.hairMat.color.getHexString(), shorts: b.shortsMat.color.getHexString() },
        vis: { hairG: b.hairG.visible, hairF: b.hairF.visible, pony: b.pony.visible, skirt: b.skirt.visible }, spec: (b.faceTx.canvas||b.faceTx.image||{}).__faceSpec }; }""")
    print('after toggle', json.dumps(r, ensure_ascii=False))
    pg.wait_for_timeout(200)
    pg.screenshot(path=OUT + '/fem-bag.png')
    # 클로즈업 (가방 숨기고)
    pg.evaluate("""() => { const S = window.__SR; document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('hud').style.opacity = '0'; S.heroCloseup({ d: 1.05, side: -0.30, h: 1.53, ty: 1.48, front: true }); }""")
    pg.wait_for_timeout(150)
    pg.screenshot(path=OUT + '/fem-closeup.png')
    pg.evaluate("() => window.__SR.heroCloseup({ d: 0.90, side: -0.10, h: 1.68, ty: 1.665, front: true })")
    pg.wait_for_timeout(120)
    pg.screenshot(path=OUT + '/fem-face.png')
    # 인게임 3인칭
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26); }""")
    pg.wait_for_timeout(120)
    ig = pg.evaluate("""() => { const S = window.__SR; const b = S.body(); const o = S.G && S.G; return { phase: S.G.phase, info: S.info(), gender: b.gender, calls: S.info().calls, aiGender: (window.__SR.oppGender ? window.__SR.oppGender() : (S.G.aiGender || null)) }; }""")
    print('ingame', json.dumps(ig, ensure_ascii=False))
    pg.screenshot(path=OUT + '/fem-ingame.png')
    print('errs', errs[:5])
    br.close()
