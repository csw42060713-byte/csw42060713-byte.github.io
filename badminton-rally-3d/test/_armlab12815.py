"""v1.28.15 — 스윙 도중 팔 후보값 그리드 탐색(armTestL) — 실제 몸통 상태 위에서 라켓 위치 측정."""
import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9344
P.serve(PORT)

M = """() => { const b = window.__SR.body();
  const w = (o) => { const V = new (Object.getPrototypeOf(b.root.position).constructor)(0,0,0); o.getWorldPosition(V); return [ +(V.x-b.root.position.x).toFixed(2), +V.y.toFixed(2), +(V.z-b.root.position.z).toFixed(2) ]; };
  const rh = w(b.racketHead), hand = w(b.armL.hand);
  return { rh, hand, elb: w(b.armL.elbow), sh: w(b.armL.shoulder), dir: [rh[0]-hand[0], rh[1]-hand[1], rh[2]-hand[2]].map(x=>+x.toFixed(2)) };
}"""

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=armlab' % PORT, w=390, h=560)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    import json
    base_p = 0.62 - (1 / 60) / 0.50
    combos = [(0.10, 0.25, -2.30), (0.10, 0.25, -2.55), (0.00, 0.20, -2.65), (-0.15, 0.22, -2.55),
              (0.20, 0.30, -2.45), (0.05, 0.35, -2.70), (-0.25, 0.18, -2.30)]
    for (rx, rz, re) in combos:
        st = dict(ready=1, crouch=0.2, swing=dict(type='smash', p=base_p), scHold=base_p * 0.5,
                  armTestR=dict(rx=rx, rz=rz, re=re))
        pg.evaluate("(o) => { window.__SR.poseLab(o, 50); }", st)
        m = pg.evaluate(M.replace('b.armL.hand', 'b.armR.hand').replace('b.racketHead', 'b.armR.elbow'))
        print('rx %5.2f rz %4.2f re %5.2f | elbowR %-22s handL %s' % (rx, rz, re, m['rh'], m['hand']))
    b.close()
