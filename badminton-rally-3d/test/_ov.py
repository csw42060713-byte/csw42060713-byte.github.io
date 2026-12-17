import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9244
P.serve(PORT)
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=ov' % PORT)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(30)
    for i in range(30):
        d.tick(6)
        out = pg.evaluate("""() => {
          const ids = ['hint','toast','callout','hit-tag','swipe-badge','shuttle-ind','land-ind','netbanner'];
          const r = {};
          for (const id of ids) { const e = document.getElementById(id); if (!e) continue; const st = getComputedStyle(e); const b = e.getBoundingClientRect();
            if (st.opacity === '0' || st.display === 'none' || b.width < 2) continue;
            r[id] = { t: e.textContent.trim().slice(0, 28), y: Math.round(b.y), x: Math.round(b.x), w: Math.round(b.width), h: Math.round(b.height) }; }
          return r; }""")
        if out:
            print(i, json.dumps(out, ensure_ascii=False))
    b.close()
