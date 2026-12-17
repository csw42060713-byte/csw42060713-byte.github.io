import json, os, sys, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9212
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?nc=diag' % PORT
errs = []
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE, errs=errs)
    print('pace', pg.evaluate("() => window.__SR.pace()"))
    # 5초간 프레임 수
    n = pg.evaluate("""async () => {
      let n = 0; const t0 = performance.now();
      await new Promise((res) => { const f = () => { n++; if (performance.now() - t0 < 3000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
      return { frames: n, ms: performance.now() - t0 };
    }""")
    print('fps', n)
    print('pace2', pg.evaluate("() => window.__SR.pace()"))
    b.close()
print('errs', errs)
