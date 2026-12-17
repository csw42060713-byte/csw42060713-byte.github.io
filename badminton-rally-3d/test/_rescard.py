import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9271
P.serve(PORT)
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=rc' % PORT)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(30)
    pg.evaluate("() => { const S = window.__SR; S.end(); }")
    d.tick(20)
    print(json.dumps(pg.evaluate("""() => {
      const q = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
        return { y: Math.round(r.y), h: Math.round(r.height), w: Math.round(r.width), disp: st.display, ov: st.overflow, vis: st.visibility, oh: e.naturalHeight, ow: e.naturalWidth, op: st.opacity }; };
      return { result: q('#result'), card: q('.res-card'), wrap: q('.res-card-wrap'), img: q('#res-card'), body: q('.res-body'), btns: q('#result .ov-btns'), h: innerHeight };
    }"""), ensure_ascii=False, indent=1))
    d.shot(P.ROOT + '/downloads/res-check.png')
    b.close()
