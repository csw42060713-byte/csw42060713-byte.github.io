import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9482)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9482/?test=1&nc=sdq', 390, 844, errs, tag='t')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4); }")
    def sd(n, tag):
        r = pg.evaluate("""(a) => { const S = window.__SR; const h = S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: 1 }, a.n); const b = S.body();
          const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements; const nn=[e[8],e[9],e[10]]; const ln=Math.hypot(...nn);
          return { kL: h.kneeL, kR: h.kneeR, hipY: h.hipY, rh: h.racketHead, n: nn.map((v)=>+(v/ln).toFixed(2)), hx: +b.hips.position.x.toFixed(3) }; }""", {'n': n})
        print(tag, json.dumps(r))
    sd(150, 'fresh150')
    pg.evaluate("() => { const S = window.__SR; for (const pv of [0.30,0.38,0.60,0.72]) S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: pv }, scHold: pv*0.5 }, 30); }")
    sd(150, 'afterSmash150')
    sd(150, 'more150')
    sd(300, 'more300')
    br.close()
