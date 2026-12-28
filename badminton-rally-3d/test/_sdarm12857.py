# -*- coding: utf-8 -*-
"""v1.28.57 — 사이드 수비 백핸드 라켓팔(어깨·팔꿈치) 탐색: 손 목표 (0.80, 0.70, 0.28)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9468
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857sa' % PORT

JS = """(c) => {
  const S = window.__SR;
  // 몸 상태 고정(백핸드 사이드 수비)
  S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir }, 120);
  const R = S.body().root; R.updateMatrixWorld(true);
  const v3 = (o) => { const m = o.matrixWorld.elements; return [m[12] - R.position.x, m[13], m[14] - R.position.z]; };
  const tgt = c.hand;
  let best = null;
  const rnd = (a, b) => a + Math.random() * (b - a);
  for (let i = 0; i < c.n; i++) {
    const sx = rnd(c.sx[0], c.sx[1]), sy = rnd(c.sy[0], c.sy[1]), sz = rnd(c.sz[0], c.sz[1]), ex = rnd(c.ex[0], c.ex[1]);
    S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir, armTestL: { sx: sx, sz: sz, sy: sy, ex: ex, wr: 0.44, roll: -0.36, yaw: 0.34 } }, 1);
    const b = S.body(); const h = v3(b.armL.hand);
    const d = Math.hypot(h[0] - tgt[0], h[1] - tgt[1], h[2] - tgt[2]);
    if (!best || d < best.d) best = { d: +d.toFixed(3), sx: +sx.toFixed(2), sz: +sz.toFixed(2), sy: +sy.toFixed(2), ex: +ex.toFixed(2), hand: h.map((v) => +v.toFixed(2)), el: v3(b.armL.elbow).map((v) => +v.toFixed(2)) };
  }
  return best;
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='sa')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3); }")
    print('back hand search', json.dumps(pg.evaluate(JS, {'dir': -1, 'hand': [0.80, 0.70, 0.28], 'n': 1500, 'sx': [-2.4, 0.4], 'sy': [-1.3, 1.3], 'sz': [-1.4, 1.4], 'ex': [-1.5, 0.3]})))
    print('errs', errs[:3])
    br.close()
