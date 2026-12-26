"""v1.28.36 — 오버헤드 임팩트 팔 자세 파라미터(sx,sz,sy,ex) 캘리브레이션 프로브.

  python3 test/_armprobe12836.py [type]

poseLab(정지 자세)로 smash/jumpSmash hit(p=0.62) 상태에서 armTest 로
어깨·팔꿈치·손목·라켓 헤드의 월드 위치를 재고, 목표(수직 10~18°)에 맞는
(sx, sz, sy, ex) 를 탐색으로 찾습니다.
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9412
TYPE = sys.argv[1] if len(sys.argv) > 1 else 'jumpSmash'
PP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.62

JS = r"""
([type, pp]) => {
  const S = window.__SR, b = S.body();
  const deg = (r) => r * 180 / Math.PI;
  const dur = type === 'jumpSmash' ? 0.56 : (type === 'smash' ? 0.5 : 0.46);
  const base = type === 'jumpSmash'
    ? { ready: 1, crouch: 0.2, jump: 0.62, jumpVy: -0.6, swing: { type, p: pp }, scHold: pp * dur }
    : { ready: 1, crouch: 0.2, swing: { type, p: pp }, scHold: pp * dur };
  S.poseLab(base, 40);
  const meas = (a) => {
    const r = S.poseLab(Object.assign({}, base, { armTest: a }), 2);
    const sh = r.shoulder[0], el = r.elbow[0], ha = r.hand[0], rh = r.racketHead;
    const sub = (p, q) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
    const n = (v) => Math.hypot(v[0], v[1], v[2]);
    const V = (v) => deg(Math.acos(Math.max(-1, Math.min(1, v[1] / Math.max(1e-6, n(v))))));
    const L = (v) => deg(Math.atan2(Math.abs(v[0]), Math.max(1e-6, v[1])));
    const F = (v) => deg(Math.atan2(v[2], Math.max(1e-6, v[1])));
    const ua = sub(el, sh), fa = sub(ha, el), s2h = sub(ha, sh);
    const dot = (p, q) => (p[0] * q[0] + p[1] * q[1] + p[2] * q[2]) / (n(p) * n(q));
    return { sh, el, ha, rh, uaV: V(ua), uaL: L(ua), uaF: F(ua), faV: V(fa), faL: L(fa), faF: F(fa), s2hV: V(s2h), s2hL: L(s2h), s2hF: F(s2h),
      elbowAng: deg(Math.acos(dot(ua, fa))), eDy: el[1] - sh[1], hDy: ha[1] - sh[1], hDx: ha[0] - sh[0], hDz: ha[2] - sh[2], rhRel: sub(rh, ha) };
  };
  const out = { base: meas({ sx: -2.45, sz: 1.16, ex: -0.42, sy: 0.46 }) };
  // 목표: 상완 외측 11°·앞 5°, 전완 외측 15°·앞 11°, 팔꿈치 폄(굽힘 15°), 손이 어깨 위 0.495
  const cost = (m) => {
    const c = (x, t, w) => w * (x - t) * (x - t);
    return c(m.uaL, 12, 1.0) + c(m.uaF, 14, 0.8) + c(m.faL, 13, 1.0) + c(m.faF, 5, 0.8)
      + c(m.hDy, 0.49, 2500) + c(m.hDx, -0.115, 700) + c(m.hDz, 0.135, 450) + c(m.elbowAng, 18, 1.4)
      + 4000 * Math.max(0, m.hDx + 0.085) ** 2 + 2000 * Math.max(0, m.rh[0] + 0.10) ** 2;
  };
  const keys = ['sx', 'sz', 'sy', 'ex'];
  const box = { sx: [-3.35, -1.4], sz: [0.0, 2.2], sy: [-0.6, 1.6], ex: [-1.7, -0.05] };
  const rng = (() => { let s = 987654321; return () => { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff; }; })();
  const cand = [];
  for (let i = 0; i < 260; i++) {
    // 팔이 대략 위쪽을 향하는 영역(sx <-1.8) 위주로
    const a = { sx: -1.8 - rng() * 1.5, sz: rng() * 2.0, sy: -0.4 + rng() * 1.9, ex: -1.6 + rng() * 1.5 };
    const m = meas(a); cand.push({ a, m, c: cost(m) });
  }
  cand.sort((x, y) => x.c - y.c);
  let best = null, bc = 1e18, bm = null;
  for (const st0 of cand.slice(0, 4)) {
    let cur = st0.a, cm = st0.m, cc = st0.c;
    let step = 0.35;
    for (let it = 0; it < 60; it++) {
      let improved = false;
      for (const k of keys) for (const d of [-1, 1]) {
        const t = Object.assign({}, cur); t[k] = Math.max(box[k][0], Math.min(box[k][1], t[k] + d * step));
        if (t[k] === cur[k]) continue;
        const m = meas(t), c = cost(m);
        if (c < cc - 1e-6) { cur = t; cm = m; cc = c; improved = true; }
      }
      if (!improved) step *= 0.6;
      if (step < 0.003) break;
    }
    if (cc < bc) { bc = cc; best = cur; bm = cm; }
  }
  const r4 = (o) => { const r = {}; for (const k in o) r[k] = typeof o[k] === 'number' ? +o[k].toFixed(3) : o[k]; return r; };
  out.opt = { best: r4(best), bm: r4(bm), cost: +bc.toFixed(1) };
  return out;
}
"""

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=armprobe' % PORT)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    out = pg.evaluate(JS, [TYPE, PP])
    print(TYPE, PP)
    print('base', json.dumps(out['base'], ensure_ascii=False))
    print('opt ', json.dumps(out['opt'], ensure_ascii=False))
    b.close()
