PORT = 9351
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



