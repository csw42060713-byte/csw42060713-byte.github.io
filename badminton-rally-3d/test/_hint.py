import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9242
P.serve(PORT)
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=hint' % PORT)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(30)
    print(json.dumps(pg.evaluate("""() => { const e = document.getElementById('hint'); const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
      return { txt: e.textContent, cls: e.className, x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1),
        top: st.top, bottom: st.bottom, maxw: st.maxWidth, ws: st.whiteSpace, ov: st.overflow, op: st.opacity, parent: e.parentElement.id }; }"""), ensure_ascii=False))
    d.shot(P.ROOT + '/downloads/hint-fixed.png')
    b.close()
