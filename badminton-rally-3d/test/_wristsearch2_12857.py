# -*- coding: utf-8 -*-
"""v1.28.57 — 트로피(A)·드롭(D) 손목(wr·roll) 격자 탐색 — yaw(byw)는 실코드 값 고정(A 0.30 · D 0.45)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9461
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857w2' % PORT
CASES = [
    ['D_old', 0.44, 0.45, dict(sx=-3.05, sz=0.36, sy=-0.80, ex=-1.61), [-0.05, -0.80, -0.58]],
    ['D_e', 0.44, 0.45, dict(sx=-2.95, sz=0.30, sy=-0.75, ex=-1.75), [-0.05, -0.80, -0.58]],
    ['D_f', 0.44, 0.45, dict(sx=-2.85, sz=0.25, sy=-0.85, ex=-1.85), [-0.05, -0.80, -0.58]],
    ['D_g', 0.44, 0.45, dict(sx=-2.60, sz=0.30, sy=-0.90, ex=-1.60), [-0.05, -0.80, -0.58]],
    ['D_h', 0.44, 0.45, dict(sx=-3.00, sz=0.20, sy=-0.55, ex=-1.70), [-0.05, -0.80, -0.58]],
    ['D_i', 0.44, 0.45, dict(sx=-2.70, sz=0.55, sy=-0.75, ex=-1.80), [-0.05, -0.80, -0.58]],
]
JS = """(c) => {
  const S = window.__SR;
  const tgt = c.target; const tn = Math.hypot(tgt[0], tgt[1], tgt[2]);
  const tx = tgt[0] / tn, ty = tgt[1] / tn, tz = tgt[2] / tn;
  let best = null;
  const rng = (a, b, st) => { const r = []; for (let v = a; v <= b + 1e-6; v += st) r.push(+v.toFixed(3)); return r; };
  for (const wr of rng(-1.6, 2.2, 0.4)) for (const roll of rng(-3.0, 3.0, 0.4)) {
    const r = S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: c.p }, scHold: c.p * 0.5,
      armTestL: { sx: c.base.sx, sz: c.base.sz, sy: c.base.sy, ex: c.base.ex, wr: wr, roll: roll, yaw: c.yaw } }, 20);
    const d = [r.racketHead[0] - r.hand[0][0], r.racketHead[1] - r.hand[0][1], r.racketHead[2] - r.hand[0][2]];
    const dn = Math.hypot(d[0], d[1], d[2]) || 1;
    const dot = (d[0] * tx + d[1] * ty + d[2] * tz) / dn;
    if (!best || dot > best.score) best = { score: +dot.toFixed(3), wr: wr, roll: roll, yaw: c.yaw, el: r.elbow[0], hand: r.hand[0], head: r.racketHead, rack: d.map((v) => +v.toFixed(3)) };
  }
  return best;
}"""
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='ws')
    pg.evaluate("() => { const S = window.__SR; S.start({ view: '3p' }); S.step(0.3); }")
    for name, pv, yaw, base, tgt in CASES:
        r = pg.evaluate(JS, {'p': pv, 'base': base, 'target': tgt, 'yaw': yaw})
        print(name, json.dumps(r, ensure_ascii=False))
    print('errs', errs[:3])
    br.close()
