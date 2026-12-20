"""v1.28.8 진단 — 대각 런지 프레임별 발·무릎·접지 보정 상태."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9301

JS = r"""([mx, my, holdS]) => {
  const S = window.__SR, b = S.body(), th = b.root.position.constructor;
  S.start({ diff: 'mid', view: '3p' }); S.step(0.5);
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.init = false; b.ik.last = '';
  const out = [];
  const wp = (o) => { const v = new th(); o.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
  S.input.move.x = mx; S.input.move.y = my;
  const n = Math.round(holdS * 60);
  for (let i = 0; i < n; i++) {
    S.tick(1 / 60);
    out.push({
      i, step: S.P.stepKind || '', lunge: +S.P.lunge.toFixed(2), bl: +b.lunge.toFixed(2), w: +b.ik.w.toFixed(2),
      yaw: +b.root.rotation.y.toFixed(3),
      hipY: +b.hips.position.y.toFixed(3), hipYc: +(b._hipY || 0).toFixed(3), plant: +(b._plant || 0).toFixed(3),
      bodyY: +b.body.position.y.toFixed(3), bodyRot: [+b.body.rotation.x.toFixed(3), +b.body.rotation.z.toFixed(3)],
      pelvis: +(b.hips.rotation.y || 0).toFixed(3),
      aL: wp(b.legL.ankle), aR: wp(b.legR.ankle),
      ikL: { x: +b.ik.L.x.toFixed(3), z: +b.ik.L.z.toFixed(3), sw: +b.ik.L.swing.toFixed(2), y: +b.ik.L.y.toFixed(3) },
      ikR: { x: +b.ik.R.x.toFixed(3), z: +b.ik.R.z.toFixed(3), sw: +b.ik.R.swing.toFixed(2), y: +b.ik.R.y.toFixed(3) },
      hL: +b.legL.hip.rotation.x.toFixed(3), hR: +b.legR.hip.rotation.x.toFixed(3),
      kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
      spL: +b.legL.hip.rotation.z.toFixed(3), spR: +b.legR.hip.rotation.z.toFixed(3),
      hyL: +b.legL.hip.rotation.y.toFixed(3), hyR: +b.legR.hip.rotation.y.toFixed(3),
      ankY: [+b.legL.ankle.position.y.toFixed(3), +b.legR.ankle.position.y.toFixed(3)],
      ord: b.legL.hip.rotation.order,
    });
  }
  return out;
}"""


def main():
    outj = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=diagl1288' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        res = {}
        for name, mx, my in (('diagFwdR', -0.70, -0.70), ('diagFwdL', 0.70, -0.70)):
            res[name] = pg.evaluate(JS, [mx, my, 0.32])
        print('errors', errs)
        if outj:
            json.dump(res, open(outj, 'w'))
        b.close()


if __name__ == '__main__':
    main()
