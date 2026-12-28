import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9477)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9477/?test=1&nc=h', 390, 844, errs, tag='h')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.serve('long'); S.step(0.26); }")
    pg.wait_for_timeout(1300)
    r = pg.evaluate("""() => { const t = document.getElementById('toast'); const c = getComputedStyle(t);
      return { cls: t.className, text: t.textContent, color: c.color, bg: c.backgroundColor, op: c.opacity, z: c.zIndex, top: c.top, display: c.display }; }""")
    print(json.dumps(r, ensure_ascii=False))
    pg.screenshot(path='/workspace/work/scratch57/ui57/toast-post.png')
    br.close()
