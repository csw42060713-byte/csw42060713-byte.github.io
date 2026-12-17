import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9223
P.serve(PORT)
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=q' % PORT)
    print(json.dumps(pg.evaluate("""() => {
      const q = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
        return { x: +r.x.toFixed(1), w: +r.width.toFixed(1), pad: st.padding, mar: st.margin, ov: st.overflowX, tf: st.transform, sc: e.scrollLeft }; };
      const cards = [...document.querySelectorAll('.qu-card')].map((e) => { const r = e.getBoundingClientRect(); return { x: +r.x.toFixed(1), w: +r.width.toFixed(1), txt: e.textContent.trim().slice(0, 12) }; });
      const icons = [...document.querySelectorAll('.qu-card .qu-ico, .qu-card i')].slice(0, 6).map((e) => { const r = e.getBoundingClientRect(); return { x: +r.x.toFixed(1), w: +r.width.toFixed(1), cls: e.className }; });
      return { row: q('#qu-row'), wrap: q('#quick-up'), menu: q('.menu'), cards, icons, vw: innerWidth };
    }"""), ensure_ascii=False, indent=1))
    b.close()
