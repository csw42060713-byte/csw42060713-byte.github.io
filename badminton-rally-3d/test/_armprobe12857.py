# -*- coding: utf-8 -*-
"""v1.28.57 — 스매시 트로피/드롭 자세 후보 관절값 탐색 (armTestL).
  python3 test/_armprobe12857.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9458
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857p' % PORT

CANDS = {
    'A10': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=1.30, roll=0.40, yaw=0.0),
    'A11': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=0.0, roll=-1.0, yaw=0.0),
    'A12': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=0.0, roll=1.0, yaw=0.0),
    'A13': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=1.2, roll=-1.0, yaw=0.0),
    'A14': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=0.0, roll=0.0, yaw=0.0),
    'A15': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.55, ex=-1.50, wr=1.2, roll=-1.0, yaw=0.0),
    'A16': dict(p=0.30, sx=-1.80, sz=1.50, sy=0.45, ex=-1.50, wr=1.2, roll=-1.0, yaw=0.0),
    'A17': dict(p=0.30, sx=-1.57, sz=1.30, sy=0.45, ex=-1.50, wr=1.2, roll=-1.0, yaw=0.0),
    'A18': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=-0.6, roll=-1.2, yaw=0.0),
    'A19': dict(p=0.30, sx=-1.57, sz=1.50, sy=0.35, ex=-1.50, wr=0.6, roll=-1.8, yaw=0.0),
}

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='pr')
    pg.evaluate("""() => { const S = window.__SR; S.start({ view: '3p' }); S.step(0.3); }""")
    for name, c in CANDS.items():
        r = pg.evaluate("""(c) => { const S = window.__SR;
          const r = S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: c.p }, scHold: c.p * 0.5,
            armTestL: { sx: c.sx, sz: c.sz, sy: c.sy, ex: c.ex, wr: c.wr, roll: c.roll, yaw: c.yaw } }, 40);
          const v = (a, b) => [+(a[0] - b[0]).toFixed(3), +(a[1] - b[1]).toFixed(3), +(a[2] - b[2]).toFixed(3)];
          return { sh: r.shoulder[0], el: r.elbow[0], hand: r.hand[0], head: r.racketHead,
            upper: v(r.elbow[0], r.shoulder[0]), fore: v(r.hand[0], r.elbow[0]), rack: v(r.racketHead, r.hand[0]), torsoY: r.torsoY }; }""", c)
        print(name, json.dumps(r, ensure_ascii=False))
    print('errs', errs[:3])
    br.close()
