/* ============================================================
 * physics.js — 셔틀콕 비행(2차 항력) · 샷 궤적 솔버 · 네트/테이프
 *  · 일반 공의 둥근 포물선이 아니라, 초반 폭발적 감속 → 거의 수직 낙하.
 * ============================================================ */
import { COURT, PHYS } from './config.js?v=1.21.0';

const G = PHYS.G;
const K = PHYS.DRAG;
const CEIL = PHYS.CEIL || 11.6;

/* v1.21 — 1:1 온라인 전용 템포 계수.
 *  궤적(착지점·네트 통과 높이)은 그대로 두고 시간만 늘립니다.
 *  속도·중력을 같은 비율로 늘리면 궤적 모양은 같고 시간만 느려지므로, 판정(착지점)은
 *  예전과 동일한데 플레이어가 반응할 시간만 길어집니다.
 *  두 브라우저가 같은 값을 쓰기 때문에 궤적도 완전히 동일합니다. */
let TEMPO = 1;
export function setTempo(k) {
  TEMPO = Math.max(0.65, Math.min(1.25, k == null ? 1 : k));
  return TEMPO;
}
export function getTempo() { return TEMPO; }

export function netTopAt(x) {
  const t = Math.min(1, Math.abs(x) / COURT.POST_X);
  return COURT.NET_POST + (COURT.NET_CENTER - COURT.NET_POST) * (1 - t * t);
}

export function makeShuttle() {
  return { x: 0, y: 1.1, z: -1.6, vx: 0, vy: 0, vz: 0, t: 0, letCord: false, net: false, landed: false };
}

function stepAccel(vx, vy, vz, out) {
  const sp = Math.sqrt(vx * vx + vy * vy + vz * vz);
  out.x = -K * sp * vx;
  out.y = -G - K * sp * vy;
  out.z = -K * sp * vz;
}

const _a = { x: 0, y: 0, z: 0 };

/**
 * 현재 상태에서 y=0 까지 시뮬레이션 (라이브 미리보기·랜딩 예측)
 * 반환: { landX, landZ, t, net, apex, hitNet }
 */
export function simulate(p, v, opt) {
  opt = opt || {};
  const dt = (opt.dt || 1 / 120) * TEMPO;
  const maxT = opt.maxT || 14;
  let x = p.x, y = p.y, z = p.z;
  let vx = v.vx, vy = v.vy, vz = v.vz;
  let t = 0, apex = y, netInfo = null;
  let ceilingHit = false;
  let prevZ = z, prevY = y, prevX = x;
  while (t < maxT) {
    stepAccel(vx, vy, vz, _a);
    // semi-implicit Euler
    vx += _a.x * dt; vy += _a.y * dt; vz += _a.z * dt;
    prevX = x; prevY = y; prevZ = z;
    x += vx * dt; y += vy * dt; z += vz * dt;
    t += dt;
    if (y > CEIL) {
      // 체육관 천장 — 위로 뚫고 나가지 않고 맞고 떨어집니다
      y = CEIL;
      if (vy > 0) vy = -Math.abs(vy) * (PHYS.CEIL_BOUNCE || 0.22);
      ceilingHit = true;
    }
    if (y > apex) apex = y;
    if (!netInfo && (prevZ < 0) !== (z < 0)) {
      const u = prevZ === z ? 0 : (0 - prevZ) / (z - prevZ);
      const xc = prevX + (x - prevX) * u;
      const yc = prevY + (y - prevY) * u;
      const top = netTopAt(xc);
      netInfo = { x: xc, y: yc, top, hit: yc < top - 0.005, tape: yc >= top - 0.045 && yc <= top + 0.1 };
      if (netInfo.hit) {
        return { landX: xc, landZ: 0, t, net: netInfo, apex, hitNet: true };
      }
    }
    if (y <= 0) {
      return { landX: x, landZ: z, t, net: netInfo, apex, hitNet: false, ceiling: ceilingHit };
    }
  }
  return { landX: x, landZ: z, t, net: netInfo, apex, hitNet: false, timeout: true, ceiling: ceilingHit };
}

/** 라이브 스텝 (게임 루프에서 직접 사용) — 반환: 이벤트 */
export function advance(s, dt) {
  const ev = {};
  dt *= TEMPO;                       // v1.21 — 온라인 템포(시간만 느리게, 궤적 동일)
  const sp = Math.sqrt(s.vx * s.vx + s.vy * s.vy + s.vz * s.vz);
  s.vx += -K * sp * s.vx * dt;
  s.vy += (-G - K * sp * s.vy) * dt;
  s.vz += -K * sp * s.vz * dt;
  const pz = s.z, py = s.y, px = s.x;
  s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt;
  s.t += dt;

  // 체육관 천장 — 클리어·로브가 위에 벽을 뚫지 않게 맞고 떨어집니다
  if (s.y > CEIL) {
    s.y = CEIL;
    if (s.vy > 0) s.vy = -Math.abs(s.vy) * (PHYS.CEIL_BOUNCE || 0.22);
    s.vx *= 0.9; s.vz *= 0.9;
    if (!s.ceiling) { s.ceiling = true; ev.ceiling = true; }
  } else if (s.ceiling && s.y < CEIL - 0.05) {
    s.ceiling = false;
  }

  if (!s.net && (pz < 0) !== (s.z < 0)) {
    const u = pz === s.z ? 0 : (0 - pz) / (s.z - pz);
    const xc = px + (s.x - px) * u;
    const yc = py + (s.y - py) * u;
    const top = netTopAt(xc);
    s.net = true;
    s.netX = xc;
    if (yc < top - 0.05) {
      // 줄에 걸림 — 앞으로 못 넘고 힘을 잃고 툭 떨어짐
      s.x = xc; s.y = yc; s.z = 0;
      s.vx *= 0.05; s.vz = -Math.abs(s.vz) * 0.05; s.vy = Math.min(s.vy, 0.2);
      ev.hitNet = true;
      ev.netY = yc;
      s.caught = true;
    } else if (yc <= top + 0.11) {
      // 네트 테이프 스침 — 속도가 죽으며 넘어가거나 되돌아옴(let)
      ev.tape = true;
      ev.tapeY = yc;
      s.x = xc; s.y = yc + 0.01; s.z = 0.001;
      // 네트 테이프 — 온라인 두 클라이언트가 같은 궤적을 계산하도록 위치 기반 결정론적 난수
      const over = (Math.abs(Math.sin(xc * 12.9898 + yc * 78.233 + 3.7) * 43758.5453) % 1) < 0.55;
      s.vz = over ? Math.abs(s.vz) * 0.22 + 0.6 : -Math.abs(s.vz) * 0.18 - 0.2;
      s.vx *= 0.35;
      s.vy = over ? Math.max(s.vy * 0.3, 0.9) : -0.1;
      s.letCord = true;
      s.tumble = 1.0;
    }
  }
  if (s.y <= 0 && !s.landed) {
    s.landed = true;
    ev.land = true;
    s.y = 0;
  }
  return ev;
}

/* ---------------- 샷 솔버 ---------------- */

function landingDistFrom(from, angle, speed, ux, uz) {
  const ca = Math.cos(angle), sa = Math.sin(angle);
  const v = { vx: ux * ca * speed, vy: sa * speed, vz: uz * ca * speed };
  const r = simulate({ x: from.x, y: from.y, z: from.z }, v, { dt: 1 / 150, maxT: 10 });
  const dx = r.landX - from.x, dz = r.landZ - from.z;
  return { r, d: Math.hypot(dx, dz), along: dx * ux + dz * uz, v };
}

function solveSpeed(from, ux, uz, angle, targetDist, tol) {
  let lo = 2.5, hi = 145;
  let best = null;
  for (let i = 0; i < 16; i++) {
    const mid = (lo + hi) / 2;
    const res = landingDistFrom(from, angle, mid, ux, uz);
    if (res.r.hitNet) { lo = mid; continue; }
    const err = res.along - targetDist;
    if (best === null || Math.abs(err) < Math.abs(best.err)) best = { speed: mid, err, res };
    if (err < 0) lo = mid; else hi = mid;
  }
  if (!best) return null;
  // 한 번 더 보정 — 실제 착지 거리와 목표의 차이를 속도에 반영
  if (Math.abs(best.err) > 0.15 && best.res.along > 0.1) {
    const corr = best.speed * Math.max(0.55, Math.min(1.7, targetDist / best.res.along));
    const res2 = landingDistFrom(from, angle, corr, ux, uz);
    if (!res2.r.hitNet && Math.abs(res2.along - targetDist) < Math.abs(best.err)) {
      best = { speed: corr, err: res2.along - targetDist, res: res2 };
    }
  }
  if (Math.abs(best.err) > (tol == null ? 0.9 : tol)) return null;
  return best;
}

/**
 * from → target 지점에 떨어지는 발사 속도 계산
 * kind: 'smash' | 'clear' | 'drop' | 'drive' | 'lift' | 'net' | 'serveShort' | 'serveLong'
 */
export function solveShot(from, target, kind, opt) {
  opt = opt || {};
  const dx = target.x - from.x, dz = target.z - from.z;
  let dist = Math.hypot(dx, dz);
  if (dist < 0.25) dist = 0.25;
  const ux = dx / dist, uz = dz / dist;
  const deg = (d) => (d * Math.PI) / 180;

  if (kind === 'serveShort' || kind === 'serveLong') {
    return solveServe(from, { x: target.x, z: target.z }, kind === 'serveShort');
  }

  let angles;
  if (kind === 'smash') {
    // 스매시는 '원하는 내리꽂는 각'부터 시작해 네트를 넘길 수 있는 가장 가파른 각을 찾습니다.
    // (후위에서 각이 너무 급하면 네트에 걸리므로 자동으로 완만한 탄도로 보정)
    const a0 = opt.angle != null ? opt.angle : -12;
    angles = [];
    for (let a = Math.min(a0, 8); a <= 10; a += 2) angles.push(deg(a));
  }
  else if (kind === 'drive') angles = [deg(3), deg(7), deg(10)];
  /* v1.14 — 클리어·리프트 정점을 6.2~7.5m로 낮춥니다.
   *  실제 경기처럼 코트 끝으로 뻗었다가 떨어지고, 1인칭에서 공이 화면 위로 사라지지 않습니다.
   *  (예전 47°는 정점 8.6m — 헤드업 시점에서 상대가 화면 밖으로 밀렸습니다) */
  else if (kind === 'clear') angles = [deg(32), deg(36), deg(40), deg(44), deg(48), deg(54), deg(60), deg(66)];
  else if (kind === 'lift') angles = [deg(36), deg(41), deg(46), deg(51), deg(57), deg(64), deg(71)];
  else if (kind === 'drop' || kind === 'net') angles = [deg(10), deg(14), deg(19), deg(25), deg(32), deg(40), deg(48), deg(56)];
  else angles = [deg(20)];

  const preferFlat = kind === 'drop' || kind === 'net' || kind === 'drive';
  // 높이 밴드 — 이 안쪽 정점이 가장 좋은 해입니다(밴드를 벗어나면 가중 페널티)
  const apexBand = kind === 'clear' ? [6.2, 7.4] : (kind === 'lift' ? [3.8, 6.2] : null);
  const apexScore = (a) => {
    if (!apexBand) return 0;
    const mid = (apexBand[0] + apexBand[1]) / 2;
    const pen = a < apexBand[0] ? (apexBand[0] - a) * 3.2 : (a > apexBand[1] ? (a - apexBand[1]) * 3.2 : 0);
    return Math.abs(a - mid) + pen;
  };
  const tol = 0.85;
  let best = null;
  for (const a of angles) {
    const r = solveSpeed(from, ux, uz, a, dist, tol);
    if (!r) continue;
    // 네트를 넘지 못하거나 테이프에 스칠 정도로 낮은 해는 버린다
    const rr = r.res.r;
    const need = (kind === 'clear' || kind === 'lift') ? 0.34 : (kind === 'smash' ? 0.22 : 0.06);
    if (rr.hitNet) continue;
    if (rr.net && rr.net.y < rr.net.top + need) continue;
    const cand = { vx: r.res.v.vx, vy: r.res.v.vx === 0 ? 0 : r.res.v.vy, vz: r.res.v.vz, apex: r.res.r.apex, angle: a, dist: r.res.along, clearance: rr.net ? rr.net.y - rr.net.top : 99 };
    if (!best) best = cand;
    else if (kind === 'smash') { if (cand.angle < best.angle) best = cand; }  // 가장 가파른(각이 작은) 유효해
    else if (apexBand) { if (apexScore(cand.apex) < apexScore(best.apex)) best = cand; }
    else if (preferFlat && cand.apex < best.apex) best = cand;
  }
  if (best) return { vel: { vx: best.vx, vy: best.vy, vz: best.vz }, apex: best.apex, ok: true, angle: best.angle * 180 / Math.PI };
  // 넘길 수 없는 위치(낮은 타점에서 강타 등) → 네트에 걸리는 궤적
  const a = angles[angles.length - 1];
  const sp = kind === 'smash' ? 32 : 20;
  const v = { vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp };
  return { vel: v, apex: from.y, ok: false, netFault: false };
}


/**
 * 서브 전용 — 낮은 타점에서도 네트를 확실히 넘기도록 (각도 × 속도) 격자 탐색
 */
export function solveServe(from, target, shortServe) {
  const dx = target.x - from.x, dz = target.z - from.z;
  const dist = Math.max(0.3, Math.hypot(dx, dz));
  const ux = dx / dist, uz = dz / dist;
  let best = null;
  for (let degA = 8; degA <= 62; degA += 2) {
    const a = (degA * Math.PI) / 180;
    for (let sp = 4; sp <= 34; sp += 1.2) {
      const v = { vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp };
      const r = simulate({ x: from.x, y: from.y, z: from.z }, v, { dt: 1 / 60, maxT: 12 });
      if (r.hitNet) continue;
      if (r.net && r.net.y < r.net.top + (shortServe ? 0.14 : 0.16)) continue;
      // 짧은 서브는 네트를 살짝 넘는 낮은 궤적만 후보로 (높게 띄우면 상대 스매시밖에 없다)
      if (shortServe && r.apex > 2.15) continue;
      const lx = r.landX - target.x, lz = r.landZ - target.z;
      const err = Math.hypot(lx, lz);
      if (err > 0.5) continue;
      // 짧은 서브는 네트를 살짝 넘는 낮은 궤적이 이상적 — 높은 해에 강한 감점
      const score = err * (shortServe ? 1.8 : 1.0) + (shortServe ? r.apex * 0.2 : -r.apex * 0.02);
      if (!best || score < best.score) best = { score, v, apex: r.apex, err };
    }
  }
  if (best) return { vel: best.v, apex: best.apex, ok: true };
  // 최후: 안전하게 높게 띄워 목표 근처로
  const a = (55 * Math.PI) / 180;
  const sp = shortServe ? 8.5 : 17;
  return { vel: { vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp }, apex: from.y, ok: false };
}
