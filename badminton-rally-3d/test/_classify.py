import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9219
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=cls' % PORT
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE)
    out = pg.evaluate("""() => {
      const S = window.__SR; const rows = [];
      const zones = ['rear', 'mid', 'front'];
      const dirs = ['up', 'down', 'flat'];
      const pows = [0.2, 0.35, 0.5, 0.7, 0.9];
      for (const z of zones) for (const d of dirs) for (const pw of pows) {
        const r = S.classify({ zone: z, dir: d, power: pw, aim: 0, contactY: z === 'rear' ? 2.6 : (z === 'mid' ? 1.6 : 1.0), air: false });
        rows.push([z, d, pw, r && r.type, r && r.label]);
      }
      return rows;
    }""")
    for r in out:
        print(r)
    print('labels', json.dumps(pg.evaluate("() => { const S = window.__SR; const o = {}; for (const t of ['clear','drop','smash','drive','push','hairpin','under','kill','net']) { try { o[t] = S.shotLabel(t); } catch(e) {} } return o; }"), ensure_ascii=False))
    b.close()
