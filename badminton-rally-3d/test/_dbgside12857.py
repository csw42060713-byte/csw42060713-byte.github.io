import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9466)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9466/?test=1&nc=x', 390, 844, errs, tag='t')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.35); }")
    out = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      const b = S.body();
      const pre = { root: b.root.position.toArray().map(v=>+v.toFixed(2)), L: [+b.ik.L.x.toFixed(2), +b.ik.L.z.toFixed(2)], R: [+b.ik.R.x.toFixed(2), +b.ik.R.z.toFixed(2)], rootset: [S.P.x, S.P.z] };
      S.setupRally({ x: -0.46, y: 2.35, z: -1.05, vx: -0.8, vy: -2.4, vz: -5.2, from: 'ai', shots: 2, px: -0.05, pz: -3.3 });
      G.lastShotType = 'smash'; G.lastShotBy = 'ai';
      const rows = [];
      for (let i = 0; i < 26; i++) { S.tick(1 / 60);
        rows.push({ f: i, sd: +(b.sideDef||0).toFixed(2), dir: +(b.sideDefDir||0).toFixed(2), r: [+b.root.position.x.toFixed(2), +b.root.position.z.toFixed(2)], L: [+b.ik.L.x.toFixed(2), +b.ik.L.z.toFixed(2)], R: [+b.ik.R.x.toFixed(2), +b.ik.R.z.toFixed(2)], w: +(b.ik.w||0).toFixed(2), fc: [+b._fc.baseHalf.toFixed(2), b._fc.leadSign, +b._fc.sdK.toFixed(2)], hipsw: +b.ik.R.swing.toFixed(2), rf: [+b.ik.R.fx.toFixed(2), +b.ik.R.tx.toFixed(2)], lsw: +b.ik.L.swing.toFixed(2) }); }
      return { pre, rows }; }""")
    print(json.dumps(out['pre']))
    for r in out['rows']: print(json.dumps(r))
    br.close()
