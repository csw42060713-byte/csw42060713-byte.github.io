import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9470)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9470/?test=1&nc=x', 390, 844, errs, tag='t')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3); }")
    for d in (1, -1):
        for n in (30, 60, 150, 150):
            r = pg.evaluate("""(a) => { const S = window.__SR; S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: a.d }, a.n);
              const b = S.body(); return { d: a.d, n: a.n, hx: +b.hips.position.x.toFixed(3), hipsX: +b.hipsX.toFixed(3), hy: +b.hips.position.y.toFixed(3), kL: +b.legL.knee.rotation.x.toFixed(2), kR: +b.legR.knee.rotation.x.toFixed(2), aL: [+b.legL.ankle.position.y.toFixed(3)] }; }""", {'d': d, 'n': n})
            print(r)
    br.close()
