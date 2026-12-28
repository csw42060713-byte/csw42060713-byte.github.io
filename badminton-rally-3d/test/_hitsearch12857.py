# -*- coding: utf-8 -*-
"""v1.28.57 — 임팩트(H) 손목(wr·roll) 격자 탐색: 라켓 방향(위·앞) + 면 법선(정면) 동시 만족."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9464
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857h' % PORT
JS = """(c) => {
  const S = window.__SR;
  const out = [];
  const rng = (a, b, st) => { const r = []; for (let v = a; v <= b + 1e-6; v += st) r.push(+v.toFixed(3)); return r; };
  // 목표: 라켓 벡터(손→헤드) 위·앞, 면 법선 +z(네트쪽)
  const tDir = [0.05, 0.42, 0.25]; const tdN = Math.hypot(...tDir);
  const tNor = [0, -0.12, 0.99];
  for (const wr of rng(-0.4, 2.4, 0.25)) for (const roll of rng(-3.0, 3.0, 0.25)) {
    const r = S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: 0.60 }, scHold: 0.30,
      armTestL: { sx: c.sx, sz: c.sz, sy: c.sy, ex: c.ex, wr: wr, roll: roll, yaw: c.yaw } }, 20);
    const b = S.body(); const g = b.racketPivot.children[0];
    g.updateWorldMatrix(true, false);
    const e = g.matrixWorld.elements; const n = [e[8], e[9], e[10]]; const ln = Math.hypot(n[0], n[1], n[2]);
    const nv = n.map((v) => v / ln);
    const d = [r.racketHead[0] - r.hand[0][0], r.racketHead[1] - r.hand[0][1], r.racketHead[2] - r.hand[0][2]];
    const dn = Math.hypot(...d);
    const aDir = (d[0] * tDir[0] + d[1] * tDir[1] + d[2] * tDir[2]) / (dn * tdN);
    const aNor = nv[0] * tNor[0] + nv[1] * tNor[1] + nv[2] * tNor[2];
    const score = aDir * 0.45 + aNor * 0.55;
    out.push({ score: +score.toFixed(3), wr: wr, roll: roll, aDir: +aDir.toFixed(2), aNor: +aNor.toFixed(2), n: nv.map((v) => +v.toFixed(2)), head: r.racketHead });
  }
  out.sort((a, b) => b.score - a.score);
  return out.slice(0, 6);
}"""
with sync_playwright() as p:
    br = P.launch(p); errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='hs')
    pg.evaluate("() => { const S = window.__SR; S.start({ view: '3p' }); S.step(0.3); }")
    for name, c in [('H_old', dict(sx=-2.95, sz=0.42, sy=0.30, ex=0.09, yaw=-0.05)),
                    ('H_alt', dict(sx=-2.95, sz=0.42, sy=0.30, ex=0.09, yaw=-0.30)),
                    ('H_alt2', dict(sx=-2.95, sz=0.42, sy=0.30, ex=0.09, yaw=0.25))]:
        r = pg.evaluate(JS, c)
        print(name, json.dumps(r, ensure_ascii=False))
    print('errs', errs[:3])
    br.close()
