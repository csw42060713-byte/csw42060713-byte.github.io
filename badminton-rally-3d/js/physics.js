/* ============================================================
 * physics.js — 셔틀콕 비행(2차 항력) · 샷 궤적 솔버 · 네트/테이프
 *  · 일반 공의 둥근 포물선이 아니라, 초반 폭발적 감속 → 거의 수직 낙하.
 * ============================================================ */
import { COURT, PHYS } from './config.js?v=1.29.06';

const G = PHYS.G;
const K = PHYS.DRAG;
const CEIL = PHYS.CEIL || 11.6;

/* v1.24 — 셔틀 템포 계수 제거.
 *  v1.21에서 1:1 온라인만 0.88배로 늦췄는데, 싱글 대비 공이 눈에 띄게 느려
 *  '1:1 대전 공이 느리다'는 제보로 이어졌습니다. 이제 싱글·1:1 모두 같은
 *  실제 배드민턴 속도(1.0배)로 날아갑니다. 두 클라이언트가 같은 물리를 돌리므로
 *  궤적 일치도 그대로 유지됩니다. (호환용 no-op 만 남겨 둡니다) */
const TEMPO = 1;
export function setTempo() { return TEMPO; }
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
 * 반환: { landX, landZ, t, net, apex, hitNet, tape }
 *
 * v1.28.60 — 예측(simulate)과 라이브 루프(advance)의 규칙을 정확히 일치시켰습니다.
 *  · 네트 걸림 임계값을 advance 와 같은 top - 0.05 로 (이전 top - 0.005 는 4.5cm 구간에서
 *    예측은 '네트 걸림', 실제는 '테이프'로 갈렸습니다)
 *  · 테이프(스침)는 advance 와 같은 결정론적 해시로 넘어감/되돌아옴을 계산해 궤적을 그대로 이어 갑니다
 *    (이전에는 표시만 하고 궤적을 날려 보내 테이프 때 낙하지점이 최대 3.2m 어긋났습니다)
 *  · 천장에 맞을 때 advance 처럼 vx·vz 를 0.9배 감쇠
 *  · 기본 스텝도 라이브와 같은 1/120 — 호출부는 dt 를 1/120 으로 넘겨야 실제 착지와 0cm 오차입니다
 */
export function simulate(p, v, opt) {
  opt = opt || {};
  const dt = (opt.dt || 1 / 120) * TEMPO;
  const maxT = opt.maxT || 14;
  let x = p.x, y = p.y, z = p.z;
  let vx = v.vx, vy = v.vy, vz = v.vz;
  let t = 0, apex = y, netInfo = null;
  let ceilingHit = false, tapeHit = false;
  let prevZ = z, prevY = y, prevX = x;
  /* v1.28.37 — 예상 궤적 아크용 선택 경로 수집(opt.path 배열에 [x,y,z] 를 pathStep 마다 push).
   *  opt.path 가 없으면 예전과 완전히 같은 계산만 합니다. */
  const path = opt.path || null;
  const pathStep = opt.pathStep || 0.05;
  let nextPathT = pathStep;
  if (path) { path.length = 0; path.push([x, y, z]); }
  while (t < maxT) {
    stepAccel(vx, vy, vz, _a);
    // semi-implicit Euler
    vx += _a.x * dt; vy += _a.y * dt; vz += _a.z * dt;
    prevX = x; prevY = y; prevZ = z;
    x += vx * dt; y += vy * dt; z += vz * dt;
    t += dt;
    if (path && t >= nextPathT && y > 0) { path.push([x, y, z]); nextPathT += pathStep; }
    if (y > CEIL) {
      // 체육관 천장 — 위로 뚫고 나가지 않고 맞고 떨어집니다 (advance 와 같은 vx·vz 감쇠 포함)
      y = CEIL;
      if (vy > 0) vy = -Math.abs(vy) * (PHYS.CEIL_BOUNCE || 0.22);
      vx *= 0.9; vz *= 0.9;
      ceilingHit = true;
    }
    if (y > apex) apex = y;
    if (!netInfo && (prevZ < 0) !== (z < 0)) {
      const u = prevZ === z ? 0 : (0 - prevZ) / (z - prevZ);
      const xc = prevX + (x - prevX) * u;
      const yc = prevY + (y - prevY) * u;
      const top = netTopAt(xc);
      const hit = yc < top - 0.05;
      const tape = !hit && yc <= top + 0.11;
      netInfo = { x: xc, y: yc, top, hit, tape };
      if (hit) {
        if (path) path.push([xc, yc, 0]);
        return { landX: xc, landZ: 0, t, net: netInfo, apex, hitNet: true, tape: false, ceiling: ceilingHit };
      }
      if (tape) {
        /* v1.28.60 — 라이브 advance 와 똑같은 결정론적 테이프 감속·방향 전환 후 궤적을 계속 굴립니다 */
        const over = (Math.abs(Math.sin(xc * 12.9898 + yc * 78.233 + 3.7) * 43758.5453) % 1) < 0.55;
        x = xc; y = yc + 0.01; z = 0.001;
        vz = over ? Math.abs(vz) * 0.22 + 0.6 : -Math.abs(vz) * 0.18 - 0.2;
        vx *= 0.35;
        vy = over ? Math.max(vy * 0.3, 0.9) : -0.1;
        tapeHit = true;
        if (path) path.push([xc, yc, 0]);
      }
    }
    if (y <= 0) {
      if (path) path.push([x, 0, z]);
      return { landX: x, landZ: z, t, net: netInfo, apex, hitNet: false, tape: tapeHit, ceiling: ceilingHit };
    }
  }
  return { landX: x, landZ: z, t, net: netInfo, apex, hitNet: false, tape: tapeHit, timeout: true, ceiling: ceilingHit }; 
}

/* v1.28.91 — 라이브 스텝마다 new {} 이벤트 객체를 만들던 것(프레임당 2~4회 + 예측 루프 수십 회 → GC 부담)을
 *  모듈 스크래치로 재사용합니다. 호출부는 반환값을 같은 프레임 안에서 즉시 읽기만 합니다. */
const _advEv = { ceiling: false, netX: 0, hitNet: false, netY: 0, tape: false, tapeY: 0, cross: undefined, land: false };
/** 라이브 스텝 (게임 루프에서 직접 사용) — 반환: 이벤트(재사용 스크래치) */
export function advance(s, dt) {
  const ev = _advEv;
  ev.ceiling = false; ev.netX = 0; ev.hitNet = false; ev.netY = 0; ev.tape = false; ev.tapeY = 0; ev.cross = undefined; ev.land = false;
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
    ev.netX = xc;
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
    } else {
      /* v1.28.76 — 깨끗하게 넘었지만 테이프에 가깝게 스치면(clear < 0.2m) 네트가 살짝 출렁이도록 여유고를 기록 */
      ev.cross = yc - top;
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
  /* v1.28.60 — 1/150 → 1/120: 라이브 advance 와 같은 고정 스텝이라 솔버가 고른 착지점이
   *  실제 착지와 일치합니다(이전에는 1/150 로 풀어 실제와 평균 5cm·최대 17cm 어긋났습니다) */
  const r = simulate({ x: from.x, y: from.y, z: from.z }, v, { dt: 1 / 120, maxT: 10 });
  const dx = r.landX - from.x, dz = r.landZ - from.z;
  return { r, d: Math.hypot(dx, dz), along: dx * ux + dz * uz, v };
}

function solveSpeed(from, ux, uz, angle, targetDist, tol) {
  let lo = 2.5, hi = 145;
  let best = null;
  for (let i = 0; i < 16; i++) {
    const mid = (lo + hi) / 2;
    const res = landingDistFrom(from, angle, mid, ux, uz);
    if (res.r.hitNet || res.r.tape) { lo = mid; continue; }   /* v1.28.60 — 테이프 스침도 '깨끗한 통과'가 아니므로 최소 속도 쪽으로 */
    const err = res.along - targetDist;
    if (best === null || Math.abs(err) < Math.abs(best.err)) best = { speed: mid, err, res };
    if (err < 0) lo = mid; else hi = mid;
  }
  if (!best) return null;
  // 한 번 더 보정 — 실제 착지 거리와 목표의 차이를 속도에 반영
  if (Math.abs(best.err) > 0.15 && best.res.along > 0.1) {
    const corr = best.speed * Math.max(0.55, Math.min(1.7, targetDist / best.res.along));
    const res2 = landingDistFrom(from, angle, corr, ux, uz);
    if (!res2.r.hitNet && !res2.r.tape && Math.abs(res2.along - targetDist) < Math.abs(best.err)) {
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
  /* v1.28.36 — 수비 드라이브(낮은 타점 후위)는 더 높은 각(14~18°)도 후보로: 네트에 걸려 리프트로 변하던 문제 해결 */
  else if (kind === 'drive') angles = (opt.angle != null && opt.angle > 10) ? [deg(opt.angle), deg(10), deg(7), deg(3)] : [deg(3), deg(7), deg(10)];
  /* v1.14 — 클리어·리프트 정점을 6.2~7.5m로 낮춥니다.
   *  실제 경기처럼 코트 끝으로 뻗었다가 떨어지고, 1인칭에서 공이 화면 위로 사라지지 않습니다.
   *  (예전 47°는 정점 8.6m — 헤드업 시점에서 상대가 화면 밖으로 밀렸습니다) */
  else if (kind === 'clear') angles = [deg(32), deg(36), deg(40), deg(44), deg(48), deg(54), deg(60), deg(66)];
  else if (kind === 'lift') angles = [deg(36), deg(41), deg(46), deg(51), deg(57), deg(64), deg(71)];
  /* v1.28.36 — 드롭·헤어핀 후보 각을 촘촘히(6°~56°, 2~4° 간격): 네트 위 마진을 10~25cm로 세밀하게 고를 수 있게 */
  else if (kind === 'drop' || kind === 'net') angles = [deg(6), deg(8), deg(10), deg(12), deg(14), deg(16), deg(19), deg(22), deg(25), deg(28), deg(32), deg(36), deg(40), deg(44), deg(48), deg(52), deg(56)];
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
  /* v1.24 — 드롭·네트드롭은 네트를 '겨우' 넘는 해를 고르던 탓에(여유 6cm) 조금만
   *  타점이 낮거나 좌우 오차가 붙어도 테이프·네트에 걸렸고, 그때마다 리프트로
   *  구제되면서 '드롭이 안 나간다'로 느껴졌습니다. 이제 여유 26cm 이상으로 넘는 해를
   *  먼저 찾고, 그것도 없을 때만 10cm로 완화합니다. 궤적은 더 높게 떠서 떨어지므로
   *  실제 드롭처럼 네트 앞에 뚝 떨어지는 모양도 더 자연스럽습니다. */
  const soft = kind === 'drop' || kind === 'net';
  /* v1.28.36 — opt.passNeed: 수비 커트는 네트 위 15cm 안팎의 낮은 마진으로 깎아 넘깁니다 */
  const passes = soft ? [opt.passNeed != null ? opt.passNeed : 0.26, 0.10] : [null];
  let best = null;
  for (const passNeed of passes) {
    for (const a of angles) {
      const r = solveSpeed(from, ux, uz, a, dist, tol);
      if (!r) continue;
      // 네트를 넘지 못하거나 테이프에 스칠 정도로 낮은 해는 버린다
      const rr = r.res.r;
      const need = passNeed != null ? passNeed
        : ((kind === 'clear' || kind === 'lift') ? 0.34 : (kind === 'smash' ? 0.22 : 0.10));
      if (rr.hitNet || rr.tape) continue;   /* v1.28.60 — 테이프 스침 궤적은 해에서 제외 */
      if (rr.net && rr.net.y < rr.net.top + need) continue;
      /* v1.24 — 버그 수정: 예전엔 vx === 0(정면으로 치는 가장 흔한 경우)일 때
       *  vy 를 0으로 만들어 버렸습니다. 그래서 드롭·클리어가 위로 뜨지 못하고
       *  네트에 걸리거나 자기 코트에 떨어졌습니다(“드롭이 안 나간다”의 주원인). */
      const vy = isFinite(r.res.v.vy) ? r.res.v.vy : 0;
      const cand = { vx: r.res.v.vx, vy, vz: r.res.v.vz, apex: r.res.r.apex, angle: a, dist: r.res.along, clearance: rr.net ? rr.net.y - rr.net.top : 99 };
      if (!best) best = cand;
      else if (kind === 'smash') { if (cand.angle < best.angle) best = cand; }  // 가장 가파른(각이 작은) 유효해
      else if (apexBand) { if (apexScore(cand.apex) < apexScore(best.apex)) best = cand; }
      else if (opt.pick === 'clearance') { if (cand.clearance < best.clearance) best = cand; }   // v1.28.36 — 수비 커트: 네트 위 마진이 가장 낮은 해
      else if (preferFlat && cand.apex < best.apex) best = cand;
    }
    if (best) break;
  }
  if (best) return { vel: { vx: best.vx, vy: best.vy, vz: best.vz }, apex: best.apex, ok: true, angle: best.angle * 180 / Math.PI };
  // 넘길 수 없는 위치(낮은 타점에서 강타 등) → 네트에 걸리는 궤적
  const a = angles[angles.length - 1];
  const sp = kind === 'smash' ? 32 : 20;
  const v = { vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp };
  return { vel: v, apex: from.y, ok: false, netFault: false };
}


/**
 * v1.27.1 — 실제 게임 루프와 똑같은 고정 스텝(advance)으로 착지점을 예측합니다.
 *  solveServe · 서브 검증 · 초보 감속 보정이 모두 이 함수를 거치므로,
 *  "솔버가 고른 착지점"과 "게임에서 실제로 떨어지는 곳"이 1cm도 어긋나지 않습니다.
 */
export function settleShot(from, vel, opt) {
  opt = opt || {};
  const dt = opt.dt || 1 / 120;
  const maxT = opt.maxT || 8;
  const s = makeShuttle();
  s.x = from.x; s.y = from.y; s.z = from.z;
  s.vx = vel.vx; s.vy = vel.vy; s.vz = vel.vz;
  s.t = 0; s.landed = false; s.net = false; s.letCord = false; s.caught = false; s.ceiling = false;
  let apex = s.y, hitNet = false, tape = false, n = 0;
  const lim = Math.ceil(maxT / dt);
  while (n < lim && s.t < maxT) {
    n += 1;
    const ev = advance(s, dt);
    if (ev.hitNet) hitNet = true;
    if (ev.tape) tape = true;
    if (s.y > apex) apex = s.y;
    if (ev.land || s.landed || s.caught) break;
  }
  return { landX: s.x, landZ: s.z, y: s.y, t: s.t, landed: !!s.landed, hitNet: hitNet || !!s.caught, tape, apex, timeout: !s.landed && !s.caught };
}

/**
 * 서브 전용 — 낮은 타점에서도 네트를 확실히 넘기도록 각도별 속도 이분 탐색.
 *  v1.27.1: 게임과 같은 1/120 고정 스텝(settleShot)으로 시뮬레이션하고,
 *  네트에 걸리거나 테이프를 맞는 해는 아예 버립니다. 목표 지점에 최대한 정확히
 *  떨어지는 해를 고르며, 어떤 목표 지점에서도 유효한 해를 찾을 때까지 넓게 탐색합니다.
 */
export function solveServe(from, target, shortServe, opt) {
  opt = opt || {};
  const dx = target.x - from.x, dz = target.z - from.z;
  const dist = Math.max(0.3, Math.hypot(dx, dz));
  const ux = dx / dist, uz = dz / dist;
  const dt = opt.dt || 1 / 120;
  const apexCap = shortServe ? (opt.apexMax != null ? opt.apexMax : 2.35) : 99;
  let best = null, fallback = null;

  const test = (degA, sp) => {
    const a = (degA * Math.PI) / 180;
    const v = { vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp };
    const r = settleShot(from, v, { dt, maxT: 6 });
    if (!r.landed) return null;
    const along = (r.landX - from.x) * ux + (r.landZ - from.z) * uz;
    const err = Math.hypot(r.landX - target.x, r.landZ - target.z);
    const clean = !r.hitNet && !r.tape;
    return { v, r, along, err, clean, apex: r.apex };
  };

  /* v1.27.1 — 각도별로 '네트를 깨끗하게 넘는 최소 속도'(spMin)를 먼저 찾고,
   *  그 위에서만 착지 거리를 이분 탐색합니다.
   *  (예전에는 테이프에 맞아 뚝 떨어지는 느린 해와, 네트를 넘겨 멀리 날아가는
   *   빠른 해 사이에 착지 거리가 불연속으로 튀어 이분 탐색이 엉뚱한 해를 골랐습니다) */
  for (let degA = 6; degA <= 68; degA += 2) {
    const top = test(degA, 44);
    if (!top) continue;
    let spMin = null;
    if (top.clean) {
      let lo = 2.0, hi = 44.0;
      for (let i = 0; i < 10; i++) {
        const mid = (lo + hi) / 2;
        const e = test(degA, mid);
        if (e && e.clean) hi = mid; else lo = mid;
      }
      spMin = hi;
    } else {
      // 44m/s 로도 깨끗하게 못 넘으면 이 각도는 버립니다(천장에 부딪히는 해 등)
      continue;
    }
    // spMin 위에서 목표 거리에 가장 가까운 깨끗한 해를 이분 탐색
    let a0 = spMin, a1 = 44, b = null;
    const consider = (e) => { if (e && e.clean && (!b || Math.abs(e.along - dist) < Math.abs(b.along - dist))) b = e; };
    consider(test(degA, spMin));
    consider(test(degA, spMin + 0.05));
    for (let i = 0; i < 11; i++) {
      const mid = (a0 + a1) / 2;
      const e = test(degA, mid);
      consider(e);
      if (!e || !e.clean) { a0 = mid; continue; }
      if (Math.abs(e.along - dist) < 0.015) break;
      if (e.along < dist) a0 = mid; else a1 = mid;
    }
    consider(test(degA, a0)); consider(test(degA, a1));
    if (!b) continue;
    const cand = { v: b.v, apex: b.apex, err: b.err, degA, r: b.r };
    if (cand.apex <= apexCap) {
      const score = cand.err * (shortServe ? 1.8 : 1.0) + (shortServe ? cand.apex * 0.2 : -cand.apex * 0.02);
      if (!best || score < best.score) best = { ...cand, score };
    }
    if (!fallback || cand.err < fallback.err) fallback = cand;
  }
  if (best) return { vel: best.v, apex: best.apex, ok: true, err: best.err, landX: best.r.landX, landZ: best.r.landZ };
  if (fallback) return { vel: fallback.v, apex: fallback.apex, ok: true, err: fallback.err, landX: fallback.r.landX, landZ: fallback.r.landZ };

  // 최후 안전망 — 촘촘한 격자로 네트를 넘고 목표에 가장 가까운 해를 찾습니다
  let last = null;
  for (let degA = 8; degA <= 72; degA += 1) {
    for (let sp = 4; sp <= 40; sp += 0.8) {
      const e = test(degA, sp);
      if (!e || !e.clean) continue;
      if (!last || e.err < last.err) last = { v: e.v, apex: e.apex, err: e.err, landX: e.r.landX, landZ: e.r.landZ };
    }
  }
  if (last) return { vel: last.v, apex: last.apex, ok: true, err: last.err, landX: last.landX, landZ: last.landZ };
  const a = (55 * Math.PI) / 180;
  const sp = shortServe ? 8.5 : 17;
  return { vel: { vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp }, apex: from.y, ok: false };
}
