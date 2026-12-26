"""v1.28.36 — 실틱 임팩트 프레임의 실제 몸통 자세 위에서 팔 각도(sx,sz,sy,ex) 최적화.

  python3 test/_hitopt12836.py jumpSmash|smash|clear|drop [targetP] [bendDeg]

표적: 상완 외측 12°·앞 14°, 전완 외측 13°·앞 5°, 팔꿈치 굽힘 ~18°, 손이 어깨 위 ~0.49m(오른쪽 -0.10)
     라켓 헤드는 손 위 오른쪽 근처, 수직에 가깝게.
실제 60Hz 틱으로 hit 프레임까지 간 뒤, 그 프레임의 torso/어깨 월드 행렬을 그대로 두고
armL 관절 회전만 바꿔 세계 좌표를 잽니다.
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9414
TYPE = sys.argv[1] if len(sys.argv) > 1 else 'jumpSmash'
TP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.62
BEND = float(sys.argv[3]) if len(sys.argv) > 3 else 18.0

JS = r"""
([type, tp, bendT]) => {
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
  if (type === 'jumpSmash') { S.jump(); for (let i = 0; i < 18; i++) S.tick(1 / 60); }
  b.swing(type, {});
  let g = 0;
  while (b.swingState && (b.swingState.t / b.swingState.dur) < tp && g < 120) { S.tick(1 / 60); g++; }
  const st = b.swingState;
  const pReal = st ? st.t / st.dur : 1;

  const V = b.root.position.constructor;
  const wp = (o) => { const v = new V(); o.getWorldPosition(v); return [v.x, v.y, v.z]; };
  const deg = (r) => r * 180 / Math.PI;
  const sub = (a, c) => [a[0] - c[0], a[1] - c[1], a[2] - c[2]];
  const nrm = (a) => Math.hypot(a[0], a[1], a[2]);
  const angV = (v) => deg(Math.acos(Math.max(-1, Math.min(1, v[1] / Math.max(1e-6, nrm(v))))));
  const angL = (v) => deg(Math.atan2(Math.abs(v[0]), Math.max(1e-6, v[1])));
  const angF = (v) => deg(Math.atan2(v[2], Math.max(1e-6, v[1])));
  const A = b.armL;
  const setAndRead = (a) => {
    A.shoulder.rotation.x = a.sx; A.shoulder.rotation.z = -a.sz; A.shoulder.rotation.y = a.sy;
    A.elbow.rotation.x = a.ex; A.hand.rotation.x = a.wr; A.hand.rotation.z = a.roll; A.hand.rotation.y = a.byw;
    b.root.updateWorldMatrix(true, true);
    const sh = wp(A.shoulder), el = wp(A.elbow), ha = wp(A.hand), rh = b.racketHead ? wp(b.racketHead) : [0, 0, 0];
    const ua = sub(el, sh), fa = sub(ha, el), s2h = sub(ha, sh);
    const dot = (p, q) => (p[0] * q[0] + p[1] * q[1] + p[2] * q[2]) / (nrm(p) * nrm(q));
    return { sh, el, ha, rh, uaV: angV(ua), uaL: angL(ua), uaF: angF(ua), faV: angV(fa), faL: angL(fa), faF: angF(fa), s2hV: angV(s2h), s2hL: angL(s2h), s2hF: angF(s2h),
      bend: deg(Math.acos(dot(ua, fa))), eDy: el[1] - sh[1], hDy: ha[1] - sh[1], hDx: ha[0] - sh[0], hDz: ha[2] - sh[2], rhRel: sub(rh, ha), rhRelSh: sub(rh, sh) };
  };
  // 현재 게임이 이 프레임에 실제로 쓴 값
  A.shoulder.updateMatrix();
  const cur = { sx: A.shoulder.rotation.x, sz: -A.shoulder.rotation.z, sy: A.shoulder.rotation.y, ex: A.elbow.rotation.x, wr: A.hand.rotation.x, roll: A.hand.rotation.z, byw: A.hand.rotation.y };
  const base = setAndRead(cur);
  const cost = (m) => {
    const c = (x, t, w) => w * (x - t) * (x - t);
    return c(m.uaL, 12, 1.0) + c(m.uaF, 14, 0.8) + c(m.faL, 13, 1.0) + c(m.faF, 5, 0.8)
      + c(m.hDy, 0.49, 2500) + c(m.hDx, -0.105, 800) + c(m.hDz, 0.135, 450) + c(m.bend, bendT, 1.4)
      + 5000 * Math.max(0, m.hDx + 0.075) ** 2 + 2500 * Math.max(0, m.rhRelSh[0] + 0.02) ** 2;
  };
  const keys = ['sx', 'sz', 'sy', 'ex'];
  const box = { sx: [-3.4, -1.4], sz: [-0.2, 2.2], sy: [-0.8, 1.7], ex: [-1.7, 0.1] };
  const rng = (() => { let s = 24681357; return () => { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff; }; })();
  const cand = [];
  for (let i = 0; i < 420; i++) {
    const a = Object.assign({}, cur, { sx: -1.9 - rng() * 1.5, sz: rng() * 1.8, sy: -0.4 + rng() * 1.9, ex: -1.5 + rng() * 1.55 });
    const m = setAndRead(a); cand.push({ a, m, c: cost(m) });
  }
  cand.sort((x, y) => x.c - y.c);
  let best = null, bc = 1e18, bm = null;
  for (const st0 of cand.slice(0, 4)) {
    let c0 = Object.assign({}, st0.a), cm = st0.m, cc = st0.c, step = 0.35;
    for (let it = 0; it < 70; it++) {
      let imp = false;
      for (const k of keys) for (const d of [-1, 1]) {
        const t = Object.assign({}, c0); t[k] = Math.max(box[k][0], Math.min(box[k][1], t[k] + d * step));
        if (t[k] === c0[k]) continue;
        const m = setAndRead(t), c = cost(m);
        if (c < cc - 1e-6) { c0 = t; cm = m; cc = c; imp = true; }
      }
      if (!imp) step *= 0.6;
      if (step < 0.002) break;
    }
    if (cc < bc) { bc = cc; best = c0; bm = cm; }
  }
  // 라켓 면(wr, roll, byw)은 그대로 두고 최적 팔에서 라켓 헤드 상대 위치를 확인
  const r3 = (v) => v.map(x => +x.toFixed(3));
  const fmt = (m) => ({ uaV: +m.uaV.toFixed(1), uaL: +m.uaL.toFixed(1), uaF: +m.uaF.toFixed(1), faV: +m.faV.toFixed(1), faL: +m.faL.toFixed(1), faF: +m.faF.toFixed(1),
    s2hV: +m.s2hV.toFixed(1), s2hL: +m.s2hL.toFixed(1), s2hF: +m.s2hF.toFixed(1), bend: +m.bend.toFixed(1), eDy: +m.eDy.toFixed(3), hDy: +m.hDy.toFixed(3),
    hDx: +m.hDx.toFixed(3), hDz: +m.hDz.toFixed(3), rh: r3(sub(m.rh, b.root.position.toArray())), rhRel: r3(m.rhRel), ha: r3(sub(m.ha, b.root.position.toArray())), el: r3(sub(m.el, b.root.position.toArray())), sh: r3(sub(m.sh, b.root.position.toArray())) });
  return { pReal: +pReal.toFixed(3), frame: g, jy: +P.jy.toFixed(2), cur: Object.fromEntries(Object.entries(cur).map(([k, v]) => [k, +v.toFixed(3)])), base: fmt(base),
    opt: { a: Object.fromEntries(Object.entries(best).map(([k, v]) => [k, +v.toFixed(3)])), m: fmt(bm), cost: +bc.toFixed(1) } };
}
"""

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=hitopt' % PORT)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    out = pg.evaluate(JS, [TYPE, TP, BEND])
    print(TYPE, 'targetP', TP)
    print('frame p=%s i=%d jy=%s' % (out['pReal'], out['frame'], out['jy']))
    print('cur  ', json.dumps(out['cur'], ensure_ascii=False))
    print('base ', json.dumps(out['base'], ensure_ascii=False))
    print('opt  ', json.dumps(out['opt'], ensure_ascii=False))
    b.close()
