"""v1.28.12 진단 — 가위차기(지상 스매시) · 대각 런지 복귀 진입 프레임별 발·IK 목표·접지 상태."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9321

PROBE = r"""
(() => {
  const S = window.__SR, b = S.body(), th = b.root.position.constructor;
  const V = new th();
  const wp = (o) => { o.getWorldPosition(V); return [+V.x.toFixed(3), +V.y.toFixed(3), +V.z.toFixed(3)]; };
  window.__D = (i, ph) => {
    const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
    let lowL = 1e9, lowR = 1e9;
    for (const [leg, set] of [[b.legL, (v)=>{lowL=v;}], [b.legR, (v)=>{lowR=v;}]]) {
      const st = [leg.ankle];
      while (st.length) {
        const o = st.pop();
        for (const c of o.children) {
          if (c.isMesh && c.geometry && c.geometry.attributes.position) {
            const pa = c.geometry.attributes.position;
            for (let k = 0; k < pa.count; k++) {
              V.set(pa.getX(k), pa.getY(k), pa.getZ(k)); c.localToWorld(V);
              if (V.y < lowL && leg === b.legL) lowL = V.y;
              if (V.y < lowR && leg === b.legR) lowR = V.y;
            }
          } else st.push(c);
        }
      }
    }
    return {
      i, ph: ph || '',
      x: +S.P.x.toFixed(3), z: +S.P.z.toFixed(3),
      step: S.P.stepKind || '', stepT: +(S.P.stepT || 0).toFixed(2),
      bj: +(S.P.bodyJump || 0).toFixed(3), jy: +(S.P.jy || 0).toFixed(3),
      lunge: +(S.P.lunge || 0).toFixed(2), bl: +b.lunge.toFixed(3),
      recT: +(S.P.recoverT || 0).toFixed(2),
      w: +b.ik.w.toFixed(2), ikM: +(b.ikMix || 0).toFixed(2), jumpY: +b.jumpY.toFixed(3),
      scT: +b.scT.toFixed(3), scK: b.scKick,
      hipY: +b.hips.position.y.toFixed(3), hipYc: +(b._hipY || 0).toFixed(3), plant: +(b._plant || 0).toFixed(3),
      bodyY: +b.body.position.y.toFixed(3), bodyZ: +b.body.position.z.toFixed(3),
      lean: +b.lean.toFixed(3), bodyRX: +b.body.rotation.x.toFixed(3), rootYaw: +b.root.rotation.y.toFixed(3),
      aL, aR, lowL: +lowL.toFixed(4), lowR: +lowR.toFixed(4),
      ikL: { x: +b.ik.L.x.toFixed(3), z: +b.ik.L.z.toFixed(3), y: +b.ik.L.y.toFixed(3), sw: +b.ik.L.swing.toFixed(2) },
      ikR: { x: +b.ik.R.x.toFixed(3), z: +b.ik.R.z.toFixed(3), y: +b.ik.R.y.toFixed(3), sw: +b.ik.R.swing.toFixed(2) },
      rotL: [+b.legL.hip.rotation.x.toFixed(3), +b.legL.knee.rotation.x.toFixed(3), +b.legL.hip.rotation.z.toFixed(3)],
      rotR: [+b.legR.hip.rotation.x.toFixed(3), +b.legR.knee.rotation.x.toFixed(3), +b.legR.hip.rotation.z.toFixed(3)],
      ankPos: [+b.legL.ankle.position.y.toFixed(3), +b.legR.ankle.position.y.toFixed(3)],
      pel: +b.hips.rotation.y.toFixed(2),
      tors: [+b.torso.rotation.x.toFixed(2), +b.torso.rotation.y.toFixed(2)],
      sw: b.swingState ? b.swingState.type : '', sp: b.swingState ? +(Math.min(1, b.swingState.t / b.swingState.dur)).toFixed(3) : -1,
    };
  };
})()
"""

JS_SCISSOR = r"""() => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  const out = [];
  let hitDone = false;
  b.swing('smash', {});
  for (let i = 0; i <= 84; i++) {
    S.tick(1 / 60);
    if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
      S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; S.P.bodyJump = 0.22; hitDone = true;
    }
    out.push(window.__D(i));
  }
  return out;
}"""

JS_DIAG = r"""([mx, my]) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  S.input.move.x = mx; S.input.move.y = my;
  const out = [];
  for (let i = 0; i < 20; i++) { S.tick(1 / 60); out.push(window.__D(i, 'go')); }
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  out.push(window.__D(20, 'hit'));
  for (let j = 1; j <= 78; j++) { S.tick(1 / 60); out.push(window.__D(20 + j, 'rec')); }
  return out;
}"""


def main():
    outj = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    P.serve(PORT)
    res = {}
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=diag12812' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        pg.evaluate("() => { " + PROBE + " }")
        res['scissor'] = pg.evaluate(JS_SCISSOR)
        res['diagFwdR'] = pg.evaluate(JS_DIAG, [-0.70, -0.70])
        res['diagFwdL'] = pg.evaluate(JS_DIAG, [0.70, -0.70])
        res['diagFwdR_straight'] = pg.evaluate(JS_DIAG, [0.0, -1.0])
        print('errors', errs)
        if outj:
            json.dump(res, open(outj, 'w'))
        b.close()


if __name__ == '__main__':
    main()
