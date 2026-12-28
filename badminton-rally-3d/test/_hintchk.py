import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9476)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9476/?test=1&nc=h', 390, 844, errs, tag='h')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); }")
    pg.evaluate("() => { const S = window.__SR; S.serve('long'); S.step(0.26); }")
    pg.wait_for_timeout(400)
    r = pg.evaluate("""() => { const h = document.getElementById('hint'); const c = getComputedStyle(h); const par = h.parentElement; const pc = getComputedStyle(par);
      return { cls: h.className, text: h.textContent, color: c.color, bg: c.backgroundColor, op: c.opacity, fs: c.fontSize, top: c.top, z: c.zIndex, inHud: !!h.closest('#hud'), parId: par.id, parOp: pc.opacity, parCls: par.className }; }""")
    print(json.dumps(r, ensure_ascii=False))
    pg.screenshot(path='/workspace/work/scratch57/ui57/hintchk.png')
    br.close()
