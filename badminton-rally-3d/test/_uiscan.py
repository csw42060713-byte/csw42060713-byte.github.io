import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9222
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=ui' % PORT

SCAN = """() => {
  const bad = [];
  const vis = (e) => { const st = getComputedStyle(e); if (st.display === 'none' || st.visibility === 'hidden') return false;
    const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
  document.querySelectorAll('*').forEach((e) => {
    if (!vis(e)) return;
    const r = e.getBoundingClientRect();
    if (r.left < -2 || r.right > innerWidth + 2) {
      let p = e, hidden = false;
      while (p && p !== document.body) { const st = getComputedStyle(p); if (st.overflow !== 'visible' && p.scrollWidth <= p.clientWidth + 1 && (p.id || p.className)) { hidden = true; break; } p = p.parentElement; }
      bad.push({ tag: e.tagName, id: e.id || '', cls: (e.className || '').toString().slice(0, 50), l: +r.left.toFixed(1), r: +r.right.toFixed(1), t: +r.top.toFixed(1), txt: (e.textContent || '').trim().slice(0, 30) });
    }
  });
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bad: bad.slice(0, 30) };
}"""

for w, h in ((390, 844), (320, 568)):
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, BASE, w=w, h=h)
        print('== viewport', w, h, 'menu', json.dumps(pg.evaluate(SCAN), ensure_ascii=False)[:1500], flush=True)
        pg.screenshot(path=P.ROOT + '/downloads/ui-%d-menu.png' % w)
        pg.click('#m-settings'); pg.wait_for_timeout(200)
        print(' setup', json.dumps(pg.evaluate(SCAN), ensure_ascii=False)[:1200], flush=True)
        pg.screenshot(path=P.ROOT + '/downloads/ui-%d-setup.png' % w)
        pg.click('#setup-close'); pg.wait_for_timeout(150)
        pg.click('#skill-open'); pg.wait_for_timeout(200)
        print(' skills', json.dumps(pg.evaluate(SCAN), ensure_ascii=False)[:1200], flush=True)
        pg.screenshot(path=P.ROOT + '/downloads/ui-%d-skills.png' % w)
        pg.click('#sk-close'); pg.wait_for_timeout(150)
        b.close()
