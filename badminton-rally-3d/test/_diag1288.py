"""v1.28.8 진단 — 샤세 프레임별 IK 목표(발) 대비 실제 발목 위치 오차와 원인 분해."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9299

JS = r"""([dir, secs]) => {
  const S = window.__SR, b = S.body(), th = b.root.position.constructor;
  const out = [];
  S.input.move.x = dir; S.input.move.y = 0;
  b.ik.dirX = -dir; b.ik.dirZ = 0; b.ik.last = ''; b.ik.init = false; b.ik.spdS = 0;
  const wp = (o) => { const v = new th(); o.getWorldPosition(v); return [v.x, v.y, v.z]; };
  const n = Math.round(secs * 60);
  const snap = (i) => {
    const hipLw = wp(b.legL.hip), hipRw = wp(b.legR.hip);
    const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
    out.push({
      i, x: +S.P.x.toFixed(3), z: +S.P.z.toFixed(3),
      spd: +Math.hypot(S.P.vx || 0, S.P.vz || 0).toFixed(2),
      rootYaw: +b.root.rotation.y.toFixed(3),
      bodyPos: [+b.body.position.x.toFixed(3), +b.body.position.y.toFixed(3), +b.body.position.z.toFixed(3)],
      bodyRot: [+b.body.rotation.x.toFixed(3), +b.body.rotation.y.toFixed(3), +b.body.rotation.z.toFixed(3)],
      hipsPos: [+b.hips.position.x.toFixed(3), +b.hips.position.y.toFixed(3), +b.hips.position.z.toFixed(3)],
      hipsRotY: +b.hips.rotation.y.toFixed(3),
      legPosZ: [+b.legL.hip.position.z.toFixed(3), +b.legR.hip.position.z.toFixed(3)],
      hipLw, hipRw, aL, aR,
      tgtL: [+b.ik.L.x.toFixed(3), +b.ik.L.y.toFixed(3), +b.ik.L.z.toFixed(3)],
      tgtR: [+b.ik.R.x.toFixed(3), +b.ik.R.y.toFixed(3), +b.ik.R.z.toFixed(3)],
      swL: +b.ik.L.swing.toFixed(2), swR: +b.ik.R.swing.toFixed(2),
      w: +b.ik.w.toFixed(2), ch: b.ik.chasse || 0, cap: +(b.ik.cap || 0).toFixed(3),
      rotL: { x: +b.legL.hip.rotation.x.toFixed(3), y: +b.legL.hip.rotation.y.toFixed(3), z: +b.legL.hip.rotation.z.toFixed(3), k: +b.legL.knee.rotation.x.toFixed(3), ky: +b.legL.knee.rotation.y.toFixed(3), ord: b.legL.hip.rotation.order },
      rotR: { x: +b.legR.hip.rotation.x.toFixed(3), y: +b.legR.hip.rotation.y.toFixed(3), z: +b.legR.hip.rotation.z.toFixed(3), k: +b.legR.knee.rotation.x.toFixed(3), ky: +b.legR.knee.rotation.y.toFixed(3), ord: b.legR.hip.rotation.order },
      ps: { hl: +b._pose.hl.toFixed(3), hr: +b._pose.hr.toFixed(3), kl: +b._pose.kl.toFixed(3), kr: +b._pose.kr.toFixed(3), sl: +b._pose.sl.toFixed(3), sr: +b._pose.sr.toFixed(3) },
      gait: { Lh: +b.ik.L.hip.toFixed(3), Lk: +b.ik.L.knee.toFixed(3), Ls: +b.ik.L.spread.toFixed(3), Rh: +b.ik.R.hip.toFixed(3), Rk: +b.ik.R.knee.toFixed(3), Rs: +b.ik.R.spread.toFixed(3) },
      turn: [+b.turnL.toFixed(3), +b.turnR.toFixed(3)],
      lean: +b.lean.toFixed(3), pelvis: +b.pelvis.toFixed(3), pcoil: +(b.pelvisCoil || 0).toFixed(3),
      plant: +(b._plant || 0).toFixed(3),
    });
  };
  for (let i = 0; i < n; i++) {
    S.tick(1 / 60);
    snap(i);
  }
  S.input.move.x = 0; S.input.move.y = 0;
  return out;
}"""


def main():
    outj = None
    if '--json' in sys.argv:
        outj = sys.argv[sys.argv.index('--json') + 1]
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=diag1288' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        res = {}
        for name, d in (('right', 1), ('left', -1)):
            pg.evaluate("() => { const S = window.__SR; S.pos(0, -1.2); S.step(0.25); }")
            res[name] = pg.evaluate(JS, [d, 0.95])
        print('errors', errs)
        if outj:
            with open(outj, 'w') as f:
                json.dump(res, f)
        b.close()


if __name__ == '__main__':
    main()
