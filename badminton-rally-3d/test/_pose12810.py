"""v1.28.10 — 포즈 주도 구간(ikW<0.9) 접지·관통·연결 실측.

점프 스매시(도약→공중→임팩트→착지→복귀), 가위차기(지상 스매시: 로딩→교차→착지→복귀),
전위/대각 런지 도달(최대 도달→임팩트→복귀)을 60Hz 연속 프레임으로 기록합니다.

프레임 항목:
  - 발목 월드 y (코트 기준, 접지=0.100) · 최저값 · 관통(<0.095/0.100) · 접지 상태 부양(>0.13)
  - 무릎 굽힘(rad/deg) · 과신전(<0.15rad) 여부 · 착지 프레임 무릎
  - 허벅지–반바지 통 관통 깊이(m)
  - 골반·몸통·팔·라켓 헤드 · 대략적 무게중심(COM) · 발 위치/보폭

  python3 test/_pose12810.py [--json out.json]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9311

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
    w: +b.ik.w.toFixed(2), lg: +b.lunge.toFixed(3),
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


def summarize(name, fr):
    n = len(fr)
    min_ank = min(min(f['aL'][1], f['aR'][1]) for f in fr)
    min_low = min(min(f['lowL'], f['lowR']) for f in fr)
    g_low = [min(f['lowL'], f['lowR']) for f in fr if (not f['air']) and f['jumpY'] < 0.04]
    lows_sorted = sorted(min(f['lowL'], f['lowR']) for f in fr)
    neutral_low = fr[0]['lowL'] if fr[0]['aL'][1] > 0.099 and not fr[0]['air'] else None
    # 접지 상태(공중 아님) 프레임: jumpY/P.air 기준
    grounded = [f for f in fr if (not f['air']) and f['jumpY'] < 0.04]
    g_min = min((min(f['aL'][1], f['aR'][1]) for f in grounded), default=None)
    g_pen95 = sum(1 for f in grounded if min(f['aL'][1], f['aR'][1]) < 0.095)
    g_pen100 = sum(1 for f in grounded if min(f['aL'][1], f['aR'][1]) < 0.100)
    # 접지 상태인데 양발 모두 부양(>0.13)
    g_float = sum(1 for f in grounded if min(f['aL'][1], f['aR'][1]) > 0.13)
    # 착지 프레임: air true → false 전이
    land_i = [fr[k]['i'] for k in range(1, n) if fr[k - 1]['air'] and not fr[k]['air']]
    # 첫 착지(점프) : jumpY가 0.15 이상이었다가 내려온 첫 프레임
    li = None
    for k in range(1, n):
        if fr[k - 1]['jumpY'] > 0.15 and fr[k]['jumpY'] <= 0.15 and fr[k]['jumpY'] < fr[k - 1]['jumpY']:
            li = k
            break
    snap = 0.0; snap_i = None
    for a, b2 in zip(fr, fr[1:]):
        dk = max(abs(b2['kL'] - a['kL']), abs(b2['kR'] - a['kR']))
        if dk > snap: snap = dk; snap_i = b2['i']
    ank_snap = 0.0; ank_snap_i = None
    for a, b2 in zip(fr, fr[1:]):
        da = max(abs(b2['aL'][1] - a['aL'][1]), abs(b2['aR'][1] - a['aR'][1]))
        if da > ank_snap: ank_snap = da; ank_snap_i = b2['i']
    kmin_all = min(min(f['kL'], f['kR']) for f in fr)
    kmin_f = min(fr, key=lambda f: min(f['kL'], f['kR']))
    hyper = [f['i'] for f in fr if min(f['kL'], f['kR']) < 0.15 and not f['air']]
    penmaxL = max(f['pen']['L']['pen'] for f in fr)
    penmaxR = max(f['pen']['R']['pen'] for f in fr)
    pen_frames = sum(1 for f in fr if max(f['pen']['L']['pen'], f['pen']['R']['pen']) > 0.0005)
    pen_bad = [f['i'] for f in fr if max(f['pen']['L']['pen'], f['pen']['R']['pen']) > 0.0005]

    def at(idx):
        if idx is None or idx < 0 or idx >= n:
            return None
        f = fr[idx]
        return {
            'i': f['i'], 't': f['t'], 'sp': f['sp'], 'scT': f['scT'], 'w': f['w'],
            'jumpY': f['jumpY'], 'hipY': f['hipY'], 'plant': f['plant'], 'land': f['land'],
            'aL': f['aL'], 'aR': f['aR'],
            'kLdeg': round(f['kL'] * 57.2958, 1), 'kRdeg': round(f['kR'] * 57.2958, 1),
            'hipLx': f['hipLx'], 'hipRx': f['hipRx'], 'spL': f['spL'], 'spR': f['spR'],
            'stance': round(((f['aL'][0] - f['aR'][0]) ** 2 + (f['aL'][2] - f['aR'][2]) ** 2) ** 0.5, 3),
            'egg': round(f['aL'][2] - f['aR'][2], 3),
            'torsoX': f['torsoX'], 'torsoY': f['torsoY'], 'torsoZ': f['torsoZ'],
            'bodyBX': f['bodyRX'], 'bodyBZ': f['bodyRZ'], 'bodyZ': f['bodyZ'], 'bodyY': f['bodyY'],
            'armR': [f['armR_sx'], f['armR_sz'], f['armR_ex']],
            'armL': [f['armL_sx'], f['armL_sz'], f['armL_ex'], f['armL_wr']],
            'com': f['com'], 'pen': [f['pen']['L']['pen'], f['pen']['R']['pen']],
            'heel': [f['heelL'], f['heelR']], 'ankY': [f['aL'][1], f['aR'][1]],
            'low': [f['lowL'], f['lowR']],
        }

    s = {
        'frames': n, 'min_ank': round(min_ank, 3),
        'low_min': round(min_low, 4),
        'g_low_min': round(min(g_low), 4) if g_low else None,
        'g_low_neg_frames': sum(1 for v in g_low if v < -0.001),
        'g_low_neg_maxmm': round(-min(g_low) * 1000, 1) if g_low and min(g_low) < 0 else 0,
        'low_over_10mm_frames': sum(1 for v in lows_sorted if v > 0.010),
        'grounded_frames': len(grounded), 'g_min_ank': round(g_min, 3) if g_min is not None else None,
        'g_pen_lt095': g_pen95, 'g_pen_lt100': g_pen100, 'g_float_gt013': g_float,
        'knee_min_rad': round(kmin_all, 3), 'knee_min_deg': round(kmin_all * 57.2958, 1),
        'knee_min_i': kmin_f['i'], 'knee_min_pair': [kmin_f['kL'], kmin_f['kR']],
        'knee_snap_max_deg': round(snap * 57.2958, 1), 'knee_snap_i': snap_i,
        'ank_snap_max': round(ank_snap, 3), 'ank_snap_i': ank_snap_i,
        'lg_max': max(f['lg'] for f in fr),
        'hyper_frames_grounded': hyper,
        'pen_max_L': round(penmaxL, 4), 'pen_max_R': round(penmaxR, 4),
        'pen_frames': pen_frames, 'pen_bad_i': pen_bad[:20],
        'hipY_range': [min(f['hipY'] for f in fr), max(f['hipY'] for f in fr)],
        'jumpY_max': max(f['jumpY'] for f in fr),
        'land_first_i': li,
        'land_knees_deg': [round(fr[li]['kL'] * 57.2958, 1), round(fr[li]['kR'] * 57.2958, 1)] if li is not None else None,
        'last': at(n - 1),
    }
    # 페이즈별 핵심 프레임
    if name == 'jumpSmash':
        apex = max(fr, key=lambda f: f['jumpY'])['i']
        s['apex_i'] = apex
        for key, idx in (('takeoff', 3), ('load', 18), ('air_apex', apex), ('air_hit', 18 + 21), ('land', li),
                         ('land+6', (li + 6) if li is not None else None), ('rec+20', (li + 20) if li is not None else None),
                         ('end', n - 1)):
            s[key] = at(idx)
    elif name == 'scissor':
        # swing p 0.30 → 로딩 끝, 0.50 → 교차, 0.62 → 임팩트, 0.84 → 착지, 1.0 → 복귀
        def idx_at_sp(target):
            for f in fr:
                if f['sw'] and f['sp'] >= target:
                    return f['i']
            return None
        for key, target in (('load', 0.30), ('cross', 0.44), ('hit', 0.62), ('land', 0.80), ('sw_end', 1.0)):
            idx = idx_at_sp(target)
            s[key + '_i'] = idx
            s[key] = at(idx)
        s['end'] = at(n - 1)
    else:
        s['hit'] = at(20 if name.startswith('diag') else 0)
        s['peak'] = at(max(range(n), key=lambda k: fr[k]['lg']))
        s['rec20'] = at(min(n - 1, (s['peak']['i'] + 20)))
        s['end'] = at(n - 1)
    return s


def main():
    outj = None
    if '--json' in sys.argv:
        outj = sys.argv[sys.argv.index('--json') + 1]
    P.serve(PORT)
    res = {}
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=pose12810' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        pg.evaluate("() => { " + PROBE_JS + " window.__SNAP = " + SNAP_JS + "; }")

        scenarios = [
            ('jumpSmash', lambda: pg.evaluate(JS_JUMP, 18)),
            ('scissor', lambda: pg.evaluate(JS_SCISSOR)),
            ('frontLunge', lambda: pg.evaluate(JS_FRONT_LUNGE)),
            ('diagFwdR', lambda: pg.evaluate(JS_DIAG_LUNGE, [-0.70, -0.70])),
            ('diagFwdL', lambda: pg.evaluate(JS_DIAG_LUNGE, [0.70, -0.70])),
        ]
        for name, fn in scenarios:
            fr = fn()
            res[name] = fr
            s = summarize(name, fr)
            print('===', name, '===')
            print(json.dumps({k: v for k, v in s.items() if not isinstance(v, dict) or k in ('land_knees_deg',)}, ensure_ascii=False))
            for k in ('takeoff', 'load', 'air_apex', 'air_hit', 'land', 'land+6', 'rec+20', 'cross', 'hit', 'peak', 'rec20', 'sw_end', 'end'):
                if k in s and s[k]:
                    v = s[k]
                    print('  %-9s i=%2d sp=%s k=(%.1f,%.1f)deg ankY=(%.3f,%.3f) low=(%.4f,%.4f) egg=%s stance=%s hipY=%s com=%s torso=(%s,%s,%s) armR=%s' % (
                        k, v['i'], v['sp'], v['kLdeg'], v['kRdeg'], v['ankY'][0], v['ankY'][1], v['low'][0], v['low'][1], v['egg'], v['stance'],
                        v['hipY'], v['com'], v['torsoX'], v['torsoY'], v['torsoZ'], v['armR']))
        print('errors', errs[:5])
        if outj:
            json.dump(res, open(outj, 'w'))
        b.close()


if __name__ == '__main__':
    main()
