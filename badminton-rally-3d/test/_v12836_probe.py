"""v1.28.36 — 실틱(60Hz) 프레임별 자세 실측 프로브(스크린샷 없음 · 빠른 반복용).

  python3 test/_v12836_probe.py [jumpSmash,smash,clear,drop] [--full]

각 프레임의 팔·발·몸통 수치를 기록해 downloads/probe12836-<type>.json 에 저장하고
단계별 요약(load/drop/prehit/hit/follow/land) + 최대 프레임 변화(스냅)를 출력합니다.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9413
OUT = P.ROOT + '/downloads'
TYPES = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'jumpSmash,smash,clear,drop').split(',')
FULL = '--full' in sys.argv

FRAME = r"""() => {
  const S = window.__SR, b = S.body(), R = b.root, P = S.P, G = S.G;
  const V = R.position.constructor, Q = R.quaternion.constructor;
  const wp = (o) => { const v = new V(); o.getWorldPosition(v); return [v.x, v.y, v.z]; };
  const sub = (a, c) => [a[0] - c[0], a[1] - c[1], a[2] - c[2]];
  const nrm = (a) => Math.hypot(a[0], a[1], a[2]);
  const deg = (r) => r * 180 / Math.PI;
  const angV = (v) => deg(Math.acos(Math.max(-1, Math.min(1, v[1] / Math.max(1e-6, nrm(v))))));
  const angL = (v) => deg(Math.atan2(Math.abs(v[0]), Math.max(1e-6, v[1])));
  const angF = (v) => deg(Math.atan2(v[2], Math.max(1e-6, v[1])));
  const shR = wp(b.armL.shoulder), elR = wp(b.armL.elbow), haR = wp(b.armL.hand);
  const shL = wp(b.armR.shoulder), elL = wp(b.armR.elbow), haL = wp(b.armR.hand);
  const rh = b.racketHead ? wp(b.racketHead) : [0, 0, 0];
  const aR = wp(b.legL.ankle), aL = wp(b.legR.ankle);   // aR = 라켓 쪽(오른발·legL), aL = 왼발(legR)
  const kR = wp(b.legL.knee), kL = wp(b.legR.knee);
  const hR = wp(b.legL.hip), hL = wp(b.legR.hip);
  const ua = sub(elR, shR), fa = sub(haR, elR), s2h = sub(haR, shR), uaL2 = sub(elL, shL), faL2 = sub(haL, elL);
  const sw2 = sub(shL, shR);
  const shYaw = deg(Math.atan2(sw2[0], sw2[2]));
  const pw2 = sub(hL, hR);
  const pelYaw = deg(Math.atan2(pw2[0], pw2[2]));
  const tq = new Q(); b.torso.getWorldQuaternion(tq);
  const up = [2 * (tq.x * tq.y - tq.w * tq.z), 1 - 2 * (tq.x * tq.x + tq.z * tq.z), 2 * (tq.y * tq.z + tq.w * tq.x)];
  const st = b.swingState;
  const rx = (v) => +v.toFixed(3);
  return {
    t: +G.now.toFixed(3), p: st ? +(st.t / st.dur).toFixed(3) : null, jy: +P.jy.toFixed(3), scT: +b.scT.toFixed(3),
    uaV: +angV(ua).toFixed(1), uaL: +angL(ua).toFixed(1), uaF: +angF(ua).toFixed(1), uaDx: +(elR[0] - shR[0]).toFixed(3),
    faV: +angV(fa).toFixed(1), faL: +angL(fa).toFixed(1), faF: +angF(fa).toFixed(1),
    s2hV: +angV(s2h).toFixed(1), s2hL: +angL(s2h).toFixed(1), s2hF: +angF(s2h).toFixed(1),
    eDy: +(elR[1] - shR[1]).toFixed(3), hDy: +(haR[1] - shR[1]).toFixed(3), hDx: +(haR[0] - shR[0]).toFixed(3), hDz: +(haR[2] - shR[2]).toFixed(3),
    haR: haR.map(rx), rh: rh.map(rx), haL: haL.map(rx), elL: elL.map(rx), haRrel: sub(haR, shR).map(rx), rhRel: sub(rh, haR).map(rx),
    footR: aR.map(rx), footL: aL.map(rx), rZ: +(aR[2] - aL[2]).toFixed(3), kneeR: +deg(b.legL.knee.rotation.x).toFixed(1), kneeL: +deg(b.legR.knee.rotation.x).toFixed(1),
    kRy: +kR[1].toFixed(3), kLy: +kL[1].toFixed(3), ankleRy: +aR[1].toFixed(3), ankleLy: +aL[1].toFixed(3),
    hipR: +deg(b.legL.hip.rotation.x).toFixed(1), hipL: +deg(b.legR.hip.rotation.x).toFixed(1),
    soleR: +(b._soleLowL == null ? 9 : b._soleLowL).toFixed(4), soleL: +(b._soleLowR == null ? 9 : b._soleLowR).toFixed(4),
    shYaw: +shYaw.toFixed(1), pelYaw: +pelYaw.toFixed(1), spineF: +deg(Math.atan2(up[2], up[1])).toFixed(1), spineS: +deg(Math.atan2(up[0], up[1])).toFixed(1),
    torsoY: +deg(b.torso.rotation.y).toFixed(1), hipsY: +deg(b.hips.rotation.y).toFixed(1),
    hipY: +b.hips.position.y.toFixed(3), bodyZ: +b.body.position.z.toFixed(3), x: +P.x.toFixed(3), z: +P.z.toFixed(3),
    ikw: +(b.ik.w||0).toFixed(2), ikm: +(b.ikMix||0).toFixed(2), land: +(S.P.land||0).toFixed(2), lg: +b.lunge.toFixed(2), scW: (b._dbgSc||0),
    sx: +b.armL.shoulder.rotation.x.toFixed(2), sz: +(-b.armL.shoulder.rotation.z).toFixed(2), sy: +b.armL.shoulder.rotation.y.toFixed(2),
    ex: +b.armL.elbow.rotation.x.toFixed(2), wr: +b.armL.hand.rotation.x.toFixed(2), roll: +b.armL.hand.rotation.z.toFixed(2),
  };
}"""

RUN = r"""([type, maxF]) => {
  const S = window.__SR, b = S.body(), P = S.P;
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  P.x = 0; P.z = -1.7; P.vx = 0; P.vz = 0; P.vy = 0;
  P.stepT = 0; P.stepHold = 0; P.lunge = 0; P.stepKind = ''; P.lungeHold = 0;
  P.recoverT = 0; P.bodyJump = 0; P.air = false; P.jy = 0; P.jvy = 0; P.jumpCd = 0; P.jumpWind = 0; P.land = 0;
  P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  const out = [];
  const jump = (type === 'jumpSmash');
  if (jump) { S.jump(); for (let i = 0; i < 18; i++) S.tick(1 / 60); }
  const f0 = window.__FRAME(); f0.i = 0; f0.ph = 'pre'; out.push(f0);
  b.swing(type, {});
  for (let i = 1; i <= maxF; i++) {
    S.tick(1 / 60);
    const f = window.__FRAME(); f.i = i; out.push(f);
  }
  return out;
}"""

PH = {'load': 0.30, 'drop': 0.42, 'prehit': 0.53, 'hit': 0.62, 'follow': 0.74, 'end': 0.995}

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=probe12836' % PORT)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    pg.evaluate("() => { window.__FRAME = " + FRAME + "; }")
    for ty in TYPES:
        fr = pg.evaluate(RUN, [ty, 115 if ty == 'jumpSmash' else 95])
        json.dump(fr, open(os.path.join(OUT, 'probe12836-%s.json' % ty), 'w'))
        print('==== ' + ty + ' ====')
        print('phase    i   p    jy   | uaV  uaL  uaF | faV  faL  faF | s2hV s2hL | eDy  hDy  hDx  hDz | rh(x,y,z)          | rZ    fR.z  fL.z | kneeR kneeL | shYaw pelYaw spineF | haL(x,y,z)')
        for nm, pp in PH.items():
            c = [f for f in fr if f['p'] != None and abs(f['p'] - pp) <= 0.012]
            f = c[0] if c else min([f for f in fr if f['p'] != None], key=lambda f: abs(f['p'] - pp), default=None)
            if not f: continue
            print('%s %4d %.2f %5.2f | %5.1f %5.1f %5.1f | %5.1f %5.1f %5.1f | %5.1f %5.1f | %+.2f %+.2f %+.2f %+.2f | (%+.2f,%+.2f,%+.2f) | %+.2f %+.2f %+.2f | %5.1f %5.1f | %5.1f %6.1f %6.1f | (%+.2f,%+.2f,%+.2f)' % (
                nm, f['i'], f['p'], f['jy'], f['uaV'], f['uaL'], f['uaF'], f['faV'], f['faL'], f['faF'], f['s2hV'], f['s2hL'], f['eDy'], f['hDy'], f['hDx'], f['hDz'],
                f['rh'][0], f['rh'][1], f['rh'][2], f['rZ'], f['footR'][2], f['footL'][2], f['kneeR'], f['kneeL'], f['shYaw'], f['pelYaw'], f['spineF'], f['haL'][0], f['haL'][1], f['haL'][2]))
        if FULL:
            print('full trace (i p | uaV uaL uaF faV faL faF | hDy hDx hDz | rZ fRz fLz | kneeR kneeL | shYaw pelYaw spineF | ankleRy ankleLy | ex sx sz sy):')
            for f in fr:
                if f['p'] is None and f['i'] > 40: continue
                print(' %3d %s jy%.2f | %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f | %+.2f %+.2f %+.2f | %+.2f %+.2f %+.2f | %5.1f %5.1f | %5.1f %6.1f %6.1f | %+.2f %+.2f | %+.2f %+.2f %+.2f %+.2f' % (
                    f['i'], ('%.2f' % f['p']) if f['p'] is not None else ' -- ', f['jy'], f['uaV'], f['uaL'], f['uaF'], f['faV'], f['faL'], f['faF'], f['hDy'], f['hDx'], f['hDz'], f['rZ'], f['footR'][2], f['footL'][2],
                    f['kneeR'], f['kneeL'], f['shYaw'], f['pelYaw'], f['spineF'], f['ankleRy'], f['ankleLy'], f['ex'], f['sx'], f['sz'], f['sy']))
        # 최대 프레임 변화(스냅)
        def mx(key, lo=0, hi=999):
            m = 0; at = 0
            for a, c in zip(fr, fr[1:]):
                if c['i'] > hi: break
                d = abs((c[key] or 0) - (a[key] or 0))
                if d > m: m = d; at = c['i']
            return m, at
        print('snap/frame: kneeR %.1f°@%d kneeL %.1f°@%d | uaV %.1f°@%d faV %.1f°@%d | shYaw %.1f°@%d pelYaw %.1f°@%d torsoY %.1f°@%d | spineF %.1f°@%d' % (
            *mx('kneeR'), *mx('kneeL'), *mx('uaV'), *mx('faV'), *mx('shYaw'), *mx('pelYaw'), *mx('torsoY'), *mx('spineF')))
        print('min sole (지면 관통): %.4f / %.4f (음수면 관통)' % (min(f['soleR'] for f in fr), min(f['soleL'] for f in fr)))
    b.close()
