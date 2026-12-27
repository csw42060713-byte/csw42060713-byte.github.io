"""SMASH RALLY 3D v1.28.28 검증 — 야간 8차: 복귀 첫 걸음(29f) 무릎 스냅 완화 · IK 걷기 지지발 밑창 접지(1.0~1.5cm 부양 제거) · 복귀 정착(73~90f) 부양 제거.
  + v1.28.18 회귀: 런지 진입 밑창 접지(20~24f) · 무릎 굽힘 하한(0.35rad) · 접지 발 미끄러짐 · 관통/과신전 0.

  python3 test/verify-v12820.py            # 로컬
  python3 test/verify-v12820.py --live     # 라이브 (nocache=12836)

같은 tick 시나리오(_pose12810.py)로 60Hz 연속 프레임을 기록해 v1.28.28 수치를 검사합니다.
"""
import argparse
import json
import math
import os
import socketserver
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9351
OUT = '/workspace/downloads'
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12836&test=1'
else:
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12820' % PORT
    P.serve(PORT)

fails = []
def check(name, ok, detail=None):
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False) if detail is not None else ''))
    if not ok:
        fails.append(name)

PROBE_JS = r"""
window.__penProbe = () => {
  const b = window.__SR.body();
  const out = {};
  const measure = (key) => {
    const leg = key === 'L' ? b.legL : b.legR;
    const hip = leg.hip, slv = leg.shortSleeve;
    const thigh = hip.children[0];
    const mesh = slv.children[0];
    b.root.updateWorldMatrix(true, true);
    const sg = mesh.geometry.attributes.position;
    const prof = new Map();
    let yMin = 1e9, yMax = -1e9;
    for (let i = 0; i < sg.count; i++) {
      const y = sg.getY(i), r = Math.hypot(sg.getX(i), sg.getZ(i));
      const k = Math.round(y * 200) / 200;
      if (!prof.has(k) || prof.get(k) < r) prof.set(k, r);
      if (y < yMin) yMin = y;
      if (y > yMax) yMax = y;
    }
    const ys = Array.from(prof.keys()).sort((a, c) => a - c);
    const rAt = (y) => {
      if (y < ys[0] || y > ys[ys.length - 1]) return -1;
      let best = 0, bd = 1e9;
      for (const k of ys) { const d = Math.abs(k - y); if (d < bd) { bd = d; best = prof.get(k); } }
      return best;
    };
    const tg = thigh.geometry.attributes.position;
    let pen = 0, outN = 0;
    for (let i = 0; i < tg.count; i++) {
      const v = new hip.position.constructor(tg.getX(i), tg.getY(i), tg.getZ(i));
      thigh.localToWorld(v);
      slv.worldToLocal(v);
      const r = Math.hypot(v.x, v.z);
      const rs = rAt(v.y);
      if (rs < 0) continue;
      if (r > rs + 0.0005) { outN++; if (r - rs > pen) pen = r - rs; }
    }
    out[key] = { pen: +pen.toFixed(4), outV: outN };
  };
  measure('L'); measure('R');
  // 신발(밑창 포함) 실제 최저 정점의 월드 y — 코트 관통(음수)/부양 판정
  const V = new (b.root.position.constructor)();
  const lowOf = (leg) => {
    let m = 1e9;
    const stack = [leg.ankle];
    while (stack.length) {
      const o = stack.pop();
      for (const c of o.children) {
        if (c.isMesh && c.geometry && c.geometry.attributes.position) {
          const pa = c.geometry.attributes.position;
          for (let i = 0; i < pa.count; i++) {
            V.set(pa.getX(i), pa.getY(i), pa.getZ(i));
            c.localToWorld(V);
            if (V.y < m) m = V.y;
          }
        } else stack.push(c);
      }
    }
    return +m.toFixed(4);
  };
  out.lowL = lowOf(b.legL); out.lowR = lowOf(b.legR);
  return out;
};
"""

SNAP_JS = r"""
() => {
  const S = window.__SR, b = S.body(), th = b.root.position.constructor;
  const pr = window.__penProbe();
  const R = b.root;
  const wp = (o) => { const v = new th(); o.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
  const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
  const kL = wp(b.legL.knee), kR = wp(b.legR.knee);
  const hLw = wp(b.legL.hip), hRw = wp(b.legR.hip);
  const shL = wp(b.armL.shoulder), shR = wp(b.armR.shoulder);
  const elL = wp(b.armL.elbow), elR = wp(b.armR.elbow);
  const haL = wp(b.armL.hand), haR = wp(b.armR.hand);
  const hd = wp(b.hips), hdTop = wp(b.head);
  // 대략 무게중심 (분절 질량 가중)
  const W = [[hd, 0.32], [hdTop, 0.08], [shL, 0.09], [shR, 0.09], [elL, 0.04], [elR, 0.04],
             [haL, 0.03], [haR, 0.03], [hLw, 0.06], [hRw, 0.06], [kL, 0.08], [kR, 0.08], [aL, 0.05], [aR, 0.05]];
  let cx = 0, cy = 0, cz = 0, ws = 0;
  for (const [p, w] of W) { cx += p[0] * w; cy += p[1] * w; cz += p[2] * w; ws += w; }
  const sw = b.swingState;
  return {
    i: 0, t: +S.G.now.toFixed(3),
    air: !!S.P.air, jy: +(S.P.jy || 0).toFixed(3), jvy: +(S.P.jvy || 0).toFixed(2),
    land: +(S.P.land || 0).toFixed(2), wind: +(S.P.jumpWind || 0).toFixed(2),
    bj: +(S.P.bodyJump || 0).toFixed(3), lunge: +(S.P.lunge || 0).toFixed(2),
    recT: +(S.P.recoverT || 0).toFixed(2), step: S.P.stepKind || '', stepT: +(S.P.stepT || 0).toFixed(2),
    sw: sw ? sw.type : '', sp: sw ? +(Math.min(1, sw.t / sw.dur)).toFixed(3) : -1,
    scT: +b.scT.toFixed(3), scK: b.scKick,
    w: +b.ik.w.toFixed(2), ikM: +(b.ikMix || 0).toFixed(3), lg: +b.lunge.toFixed(3),
    dbg: b._dbg || null,
    hipY: +b.hips.position.y.toFixed(3), plant: +(b._plant || 0).toFixed(3),
    jumpY: +b.jumpY.toFixed(3), bodyY: +b.body.position.y.toFixed(3), bodyZ: +b.body.position.z.toFixed(3),
    bodyRX: +b.body.rotation.x.toFixed(3), bodyRZ: +b.body.rotation.z.toFixed(3),
    hipsYaw: +b.hips.rotation.y.toFixed(2),
    torsoX: +b.torso.rotation.x.toFixed(2), torsoY: +b.torso.rotation.y.toFixed(2), torsoZ: +b.torso.rotation.z.toFixed(2),
    hipLx: +b.legL.hip.rotation.x.toFixed(3), hipRx: +b.legR.hip.rotation.x.toFixed(3),
    kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
    spL: +b.legL.hip.rotation.z.toFixed(3), spR: +b.legR.hip.rotation.z.toFixed(3),
    ankLx: +b.legL.ankle.rotation.x.toFixed(2), ankRx: +b.legR.ankle.rotation.x.toFixed(2),
    ankLy: +b.legL.ankle.rotation.y.toFixed(2), ankRy: +b.legR.ankle.rotation.y.toFixed(2),
    heelL: +b.heelL.toFixed(2), heelR: +b.heelR.toFixed(2),
    aL, aR,
    hipZ_L: +b.legL.hip.position.z.toFixed(3), hipZ_R: +b.legR.hip.position.z.toFixed(3),
    armL_sx: +b.armL.shoulder.rotation.x.toFixed(2), armL_sz: +b.armL.shoulder.rotation.z.toFixed(2),
    armL_ex: +b.armL.elbow.rotation.x.toFixed(2), armL_wr: +b.armL.hand.rotation.x.toFixed(2),
    armR_sx: +b.armR.shoulder.rotation.x.toFixed(2), armR_sz: +b.armR.shoulder.rotation.z.toFixed(2),
    armR_ex: +b.armR.elbow.rotation.x.toFixed(2),
    shL, shR, haL, haR,
    racket: b.racketHead ? wp(b.racketHead) : null,
    com: [+(cx / ws).toFixed(3), +(cy / ws).toFixed(3), +(cz / ws).toFixed(3)],
    pen: pr, lowL: pr.lowL, lowR: pr.lowR,
    x: +S.P.x.toFixed(3), z: +S.P.z.toFixed(3),
    yaw: +R.rotation.y.toFixed(2),
  };
}
"""

JS_JUMP = r"""(swingFrame) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;

  // 텔레포트 뒤 자세·IK·접지 보정이 안정될 때까지 정지 대기(45프레임)
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  const out = [];
  let hitDone = false;
  S.jump();
  for (let i = 0; i <= 96; i++) {
    if (i === swingFrame) b.swing('jumpSmash', {});
    S.tick(1 / 60);
    if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
      S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; hitDone = true;
    }
    const f = window.__SNAP(); f.i = i; out.push(f);
  }
  return out;
}"""

JS_SCISSOR = r"""() => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;

  // 텔레포트 뒤 자세·IK·접지 보정이 안정될 때까지 정지 대기(45프레임)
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
    const f = window.__SNAP(); f.i = i; out.push(f);
  }
  return out;
}"""

JS_FRONT_LUNGE = r"""() => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -0.85 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -0.85; S.P.vx = 0; S.P.vz = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0; S.P.recoverT = 0;
  S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpWind = 0; S.P.land = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  const out = [];
  S.input.move.x = 0; S.input.move.y = 0;
  // 전위 자세를 먼저 잡은 뒤(0.6s) 런지 최대 도달
  for (let i = 0; i < 36; i++) { S.tick(1 / 60); }
  S.P.lunge = 1; S.P.recoverT = 0.75;
  for (let i = 0; i <= 72; i++) {
    S.tick(1 / 60);
    const f = window.__SNAP(); f.i = i; out.push(f);
  }
  return out;
}"""

JS_DIAG_LUNGE = r"""([mx, my]) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;

  // 텔레포트 뒤 자세·IK·접지 보정이 안정될 때까지 정지 대기(45프레임)
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  S.input.move.x = mx; S.input.move.y = my;
  const out = [];
  for (let i = 0; i < 20; i++) { S.tick(1 / 60); const f = window.__SNAP(); f.i = i; f.ph = 'go'; out.push(f); }
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  { const f = window.__SNAP(); f.i = 20; f.ph = 'hit'; out.push(f); }
  for (let j = 1; j <= 78; j++) { S.tick(1 / 60); const f = window.__SNAP(); f.i = 20 + j; f.ph = 'rec'; out.push(f); }
  return out;
}"""



def knee_min(fr):
    return min(min(f['kL'], f['kR']) for f in fr)

def knee_snap(fr):
    m = 0.0
    for a, b in zip(fr, fr[1:]):
        m = max(m, abs(b['kL'] - a['kL']), abs(b['kR'] - a['kR']))
    return m

def entry_max(fr, i0=20, i1=24):
    return max(min(f['lowL'], f['lowR']) for f in fr if i0 <= f['i'] <= i1)

def slide(fr, key, lo, i0=20, i1=60):
    tot = 0.0; mx = 0.0; n = 0
    for a, b in zip(fr, fr[1:]):
        if a['i'] < i0 or a['i'] > i1:
            continue
        if a[lo] <= 0.018 and b[lo] <= 0.018:
            d = math.hypot(b['a' + key][0] - a['a' + key][0], b['a' + key][2] - a['a' + key][2])
            tot += d; mx = max(mx, d); n += 1
    return tot, mx, n

with sync_playwright() as p:
    br = P.launch(p)
    pg = P.page(br, BASE)
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    if args.live:
        html = pg.evaluate("() => fetch('index.html?nc=12820').then(r => r.text())")
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12820' % PORT).read().decode('utf-8')
    check('1.1 index v1.28.48 + ?v=1.28.48', 'v1.28.48' in html and '?v=1.28.48' in html, {'count': html.count('1.28.28')})
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    pg.evaluate("() => { " + PROBE_JS + " window.__SNAP = " + SNAP_JS + "; }")
    res = {}
    res['jumpSmash'] = pg.evaluate(JS_JUMP, 18)
    res['scissor'] = pg.evaluate(JS_SCISSOR)
    res['frontLunge'] = pg.evaluate(JS_FRONT_LUNGE)
    res['diagFwdR'] = pg.evaluate(JS_DIAG_LUNGE, [-0.70, -0.70])
    res['diagFwdL'] = pg.evaluate(JS_DIAG_LUNGE, [0.70, -0.70])

    # 2. 런지 진입 한 발 이상 0~1cm 접지 (대각 런지 20~24f · 전위 런지 0~12f)
    ent = {'diagFwdR': entry_max(res['diagFwdR'], 20, 24), 'diagFwdL': entry_max(res['diagFwdL'], 20, 24),
           'frontLunge': entry_max(res['frontLunge'], 0, 12)}
    for nm in ('diagFwdR', 'diagFwdL', 'frontLunge'):
        e = ent[nm]
        check('2.%s %s 런지 진입 최소 밑창 높이 ≤ 1cm' % ({'diagFwdR': '1', 'diagFwdL': '2', 'frontLunge': '3'}[nm], nm), e <= 0.010, {'entry_max': round(e, 4)})

    # 3. 관통 0 · 과신전 0
    lmin = {k: min(min(f['lowL'], f['lowR']) for f in v) for k, v in res.items()}
    check('3.1 신발 코트 관통 0 (전 시나리오 low_min ≥ −1mm)', all(v >= -0.001 for v in lmin.values()), {k: round(v, 4) for k, v in lmin.items()})
    ghyper = {k: min((min(f['kL'], f['kR']) for f in v if (not f['air']) and f['jumpY'] < 0.04), default=9) for k, v in res.items()}
    check('3.2 과신전 0 (접지 프레임 무릎 ≥ 0.15rad)', all(v >= 0.15 for v in ghyper.values()), {k: round(v, 3) for k, v in ghyper.items()})

    # 4. 무릎 굽힘 하한
    km = {k: knee_min(v) for k, v in res.items()}
    check('4.1 diagFwdL 최소 무릎 굽힘 ≥ 0.35rad (v1.28.17: 0.311)', km['diagFwdL'] >= 0.35, {'knee_min': round(km['diagFwdL'], 3)})
    check('4.2 diagFwdR 최소 무릎 굽힘 ≥ 0.35rad (v1.28.17: 0.385)', km['diagFwdR'] >= 0.35, {'knee_min': round(km['diagFwdR'], 3)})
    check('4.3 frontLunge 최소 무릎 굽힘 ≥ 0.35rad (v1.28.17: 0.324)', km['frontLunge'] >= 0.35, {'knee_min': round(km['frontLunge'], 3)})
    check('4.4 가위차기·점프 스매시 자세 보존 (knee_min ≥ 0.24 / ≥ 0.60)', km['scissor'] >= 0.24 and km['jumpSmash'] >= 0.60, {'scissor': round(km['scissor'], 3), 'jumpSmash': round(km['jumpSmash'], 3)})
    snaps = {k: round(knee_snap(v) * 57.2958, 1) for k, v in res.items()}
    check('4.5 무릎 스냅 최대 ≤ 18°/프레임 (전 시나리오)', all(v <= 18.0 for v in snaps.values()), snaps)

    # 4.6 v1.28.28 — 복귀 첫 걸음(28~33f) 무릎 스냅 완화 (v1.28.19: diagFwdR 14.21 · diagFwdL 15.24°/f)
    def snap_range(fr, lo, hi):
        m = 0.0
        for a, b in zip(fr, fr[1:]):
            if lo <= b['i'] <= hi:
                m = max(m, abs(b['kL'] - a['kL']), abs(b['kR'] - a['kR']))
        return m * 57.2958
    rsnap = {k: round(snap_range(res[k], 28, 33), 2) for k in ('diagFwdR', 'diagFwdL')}
    check('4.6 복귀 첫 걸음(28~33f) 무릎 스냅 ≤ 13°/f (v1.28.19: 14.21·15.24)', all(v <= 13.0 for v in rsnap.values()), rsnap)

    # 5. 접지 발 미끄러짐 (20~60f · 밑창 ≤ 1.8cm 접지 프레임의 수평 이동 합)
    #    v1.28.48 — 기준을 20/20/8cm 로 조입니다 (v1.28.47 실측 49.9 / 35.4 / 11.0cm → v1.28.48 8.4 / 7.6 / 1.9cm)
    sl = {}
    for nm, th in (('diagFwdR', 20), ('diagFwdL', 20), ('frontLunge', 8)):
        tl, ml, nl = slide(res[nm], 'L', 'lowL')
        tr, mr, nr = slide(res[nm], 'R', 'lowR')
        sl[nm] = {'L_cm': round(tl * 100, 1), 'R_cm': round(tr * 100, 1), 'total_cm': round((tl + tr) * 100, 1), 'max_cm': round(max(ml, mr) * 100, 1), 'limit': th}
        check('5.%s %s 접지 발 미끄러짐 완화 (L+R ≤ %dcm)' % ({'diagFwdR': '1', 'diagFwdL': '2', 'frontLunge': '3'}[nm], nm, th), (tl + tr) * 100 <= th, sl[nm])

    # 6. 허벅지–반바지 관통 0 · 가위차기 착지 부양 0
    pen = {k: sum(1 for f in v if max(f['pen']['L']['pen'], f['pen']['R']['pen']) > 0.0005) for k, v in res.items()}
    check('6.1 허벅지–반바지 관통 0프레임 (전 시나리오)', all(v == 0 for v in pen.values()), pen)
    sc_fl = sum(1 for f in res['scissor'] if (not f['air']) and f['jumpY'] < 0.04 and min(f['lowL'], f['lowR']) > 0.03)
    check('6.2 가위차기 착지 후 양발 3cm↑ 부양 0프레임 (v1.28.12 보존)', sc_fl == 0, {'frames': sc_fl})

    # 8. v1.28.28 — IK 걷기 지지발 밑창 접지·복귀 정착 부양 제거
    ikg = ('diagFwdR', 'diagFwdL', 'frontLunge')
    both08 = {k: sum(1 for f in res[k] if f['jumpY'] < 0.04 and f['lowL'] > 0.008 and f['lowR'] > 0.008) for k in ikg}
    check('8.1 IK 걷기 양발 밑창 0.8cm↑ 프레임 0 (v1.28.19: 9·20·27)', all(v == 0 for v in both08.values()), both08)
    micro = {k: sum(1 for f in res[k] if f['jumpY'] < 0.04 and min(f['lowL'], f['lowR']) > 0.010) for k in ikg}
    check('8.2 지지발 밑창 1.0cm↑ 미세 부양 프레임 0 (v1.28.19: 8·15·22)', all(v == 0 for v in micro.values()), micro)
    settle = {k: round(max((min(f['lowL'], f['lowR']) for f in res[k] if 73 <= f['i'] <= 90), default=0) * 100, 2) for k in ('diagFwdR', 'diagFwdL')}
    check('8.3 복귀 정착(73~90f) 최소 밑창 ≤ 0.5cm (v1.28.19: 1.39·2.76cm)', all(v <= 0.5 for v in settle.values()), settle)

    # 7. 콘솔·페이지 예외 0
    check('7.1 콘솔·페이지 예외 0', len(errs) == 0, errs[:5])

    rep = {
        'version': 'v1.28.48', 'live': bool(args.live), 'pass': 19 - len(fails), 'fail': len(fails), 'fails': fails,
        'recover_snap_28_33': rsnap, 'both_sole_08': both08, 'micro_float': micro, 'settle_73_90': settle,
        'entry': {k: round(v, 4) for k, v in ent.items()},
        'knee_min': {k: round(v, 3) for k, v in km.items()},
        'knee_snap_deg': snaps, 'low_min': {k: round(v, 4) for k, v in lmin.items()},
        'slide': sl, 'pen_frames': pen, 'scissor_float': sc_fl,
        'entry_frames': {k: [{'i': f['i'], 'lowL': round(f['lowL'], 4), 'lowR': round(f['lowR'], 4)} for f in res[k] if (18 <= f['i'] <= 26 if k != 'frontLunge' else f['i'] <= 14)] for k in ('diagFwdR', 'diagFwdL', 'frontLunge')},
    }
    fn = 'v12820-verify-live.json' if args.live else 'v12820-verify.json'
    json.dump(rep, open(os.path.join(OUT, fn), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'pass': rep['pass'], 'fail': rep['fail'], 'fails': fails, 'report': os.path.join(OUT, fn)}, ensure_ascii=False))
    br.close()
sys.exit(1 if fails else 0)
