# -*- coding: utf-8 -*-
"""v1.28.57 — 트로피(A)·드롭(D) 자세의 손목(wr·roll·yaw) 격자 탐색.
  python3 test/_wristsearch12857.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9459
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857w' % PORT

# name, p, arm base(sx,sz,sy,ex), racket 방향 목표(정규화 전), 추가 목표
CASES = [
    ['A_trophy', 0.30, dict(sx=-1.57, sz=1.50, sy=0.35, ex=-1.50), [0.0, 1.0, -0.15], None],
    ['A_trophy2', 0.30, dict(sx=-1.57, sz=1.42, sy=0.42, ex=-1.45), [0.0, 1.0, -0.10], None],
    ['D_drop_a', 0.44, dict(sx=-2.90, sz=0.50, sy=-0.60, ex=-1.60), [-0.10, -0.85, -0.52], None],
    ['D_drop_b', 0.44, dict(sx=-2.60, sz=0.70, sy=-0.45, ex=-1.45), [-0.10, -0.85, -0.52], None],
    ['D_drop_c', 0.44, dict(sx=-2.75, sz=0.45, sy=-0.50, ex=-1.25), [-0.05, -0.85, -0.52], None],
    ['D_drop_d', 0.44, dict(sx=-2.90, sz=0.35, sy=-0.70, ex=-1.80), [-0.05, -0.85, -0.50], None],
]

JS = """(c) => {
  const S = window.__SR;
  const P = S.state().p;
  const base = c.base;
  const tgt = c.target; const tn = Math.hypot(tgt[0], tgt[1], tgt[2]);
  const tx = tgt[0] / tn, ty = tgt[1] / tn, tz = tgt[2] / tn;
  let best = null;
  const rng = (a, b, st) => { const r = []; for (let v = a; v <= b + 1e-6; v += st) r.push(+v.toFixed(3)); return r; };
  let cache = null;
  for (const wr of rng(-1.6, 2.2, 0.4)) for (const roll of rng(-3.0, 3.0, 0.45)) for (const yaw of rng(-0.8, 0.8, 0.4)) {
    const r = S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: c.p }, scHold: c.p * 0.5,
      armTestL: { sx: base.sx, sz: base.sz, sy: base.sy, ex: base.ex, wr: wr, roll: roll, yaw: yaw } }, 20);
    const d = [r.racketHead[0] - r.hand[0][0], r.racketHead[1] - r.hand[0][1], r.racketHead[2] - r.hand[0][2]];
    const dn = Math.hypot(d[0], d[1], d[2]) || 1;
    const dot = (d[0] * tx + d[1] * ty + d[2] * tz) / dn;
    const score = dot;
    if (!best || score > best.score) best = { score: +score.toFixed(3), wr: wr, roll: roll, yaw: yaw, el: r.elbow[0], hand: r.hand[0], head: r.racketHead, rack: d.map((v) => +v.toFixed(3)) };
  }
  return best;
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='ws')
    pg.evaluate("""() => { const S = window.__SR; S.start({ view: '3p' }); S.step(0.3); }""")
    for name, pv, base, tgt, ex in CASES:
        r = pg.evaluate(JS, {'p': pv, 'base': base, 'target': tgt})
        print(name, json.dumps(r, ensure_ascii=False))
    print('errs', errs[:3])
    br.close()
